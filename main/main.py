import os
import unicodedata
import random
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv
if __package__:
    from .bonus import setup_commands
    from .scores import add_point, get_scores
    from .animals import list_animaux
    from .quiz import questions
else:
    from scores import add_point, get_scores
    from animals import list_animaux
    from quiz import questions
    from bonus import setup_commands



BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "picture"

load_dotenv(BASE_DIR / ".env")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)
setup_commands(bot, list_animaux)



# Gestion de l'environnement et synchronisation des commandes.
PYTHON_ENV = os.getenv("PYTHON_ENV", "production").strip().lower()

if PYTHON_ENV == "development":
    print("----- Mode développement ------")
    try:
        DEV_GUILD_ID = int(os.getenv("DEV_GUILD_ID", ""))
    except ValueError:
        raise ValueError(
            "En mode development, renseigne DEV_GUILD_ID avec l'identifiant "
            "de ton serveur Discord dans le fichier .env."
        ) from None
    if DEV_GUILD_ID <= 0:
        raise ValueError("DEV_GUILD_ID doit être un identifiant de serveur positif.")

    @bot.event
    async def on_ready():
        guild = discord.Object(id=DEV_GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        synced = await bot.tree.sync(guild=guild)
        print(
            f"Connecté en tant que {bot.user} - {len(synced)} commandes "
            "synchronisées pour le serveur de développement"
        )

else:
    @bot.event
    async def on_ready():
        synced = await bot.tree.sync()
        print(
            f"Connecté en tant que {bot.user} - "
            f"{len(synced)} commandes synchronisées"
        )

# Commande slash : /salut
@bot.tree.command(name="salut", description="Le bot te dit bonjour")
async def salut(interaction: discord.Interaction):
    embed = discord.Embed(
        title="\U0001f981 Salut !",
        description=f"Bienvenue {interaction.user.mention} !",
        color=discord.Color.blurple()
    )
    await interaction.response.send_message(embed=embed)

async def envoyer_fiche_animal(interaction: discord.Interaction, nom: str):
    nom = nom.strip().lower()
    cle = "".join(
        lettre for lettre in unicodedata.normalize("NFD", nom)
        if not unicodedata.combining(lettre)
    )
    if cle not in list_animaux:
        embed = discord.Embed(
            title="Animal inconnu",
            description=f"Je ne connais pas **{nom}**. Animaux disponibles : {', '.join(list_animaux)}.",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
        return

    await interaction.response.defer(thinking=True)
    infos = list_animaux[cle]
    embed = discord.Embed(
        title=f"\U0001f981 {nom.capitalize()}",
        description=infos["description"],
        color=discord.Color.green()
    )
    image_path = IMAGES_DIR / infos["image"]
    try:
        photo = discord.File(image_path, filename=image_path.name)
    except OSError:
        embed.set_footer(text="Photo indisponible pour le moment.")
        await interaction.followup.send(embed=embed)
        return

    embed.set_image(url=f"attachment://{photo.filename}")
    try:
        await interaction.followup.send(embed=embed, file=photo)
    finally:
        photo.close()

@bot.tree.command(name="animal", description="D\u00e9couvrir un animal")
async def animal(interaction: discord.Interaction, nom: str):
    await envoyer_fiche_animal(interaction, nom)

@bot.tree.command(name="animaux", description="Afficher tous les animaux")
async def animaux(interaction: discord.Interaction):
    liste = "\n".join(
        f"**{nom.capitalize()}** - {infos['description']}"
        for nom, infos in list_animaux.items()
    )
    embed = discord.Embed(
        title="\U0001f981 Les animaux de la savane",
        description=liste,
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="animal_aleatoire", description="D\u00e9couvrir un animal au hasard")
async def animal_aleatoire(interaction: discord.Interaction):
    await envoyer_fiche_animal(interaction, random.choice(list(list_animaux)))

@bot.tree.command(name="quiz", description="Quiz de la savane")
async def quiz(interaction: discord.Interaction):
    boutons = QuizView(questions, interaction.user.id)
    await interaction.response.send_message(embed=boutons.embed_question(), view=boutons)
    boutons.message = await interaction.original_response()



class QuizView(discord.ui.View):
    def __init__(self, questions, joueur_id):
        super().__init__(timeout=60)
        self.questions = list(questions)
        random.shuffle(self.questions)
        self.total_questions = len(self.questions)
        self.numero = 1
        self.question = self.questions.pop(0)
        self.joueur_id = joueur_id
        self.termine = False
        self.message = None
        self.bonnes_reponses = 0
        self.ajouter_boutons_reponses()

    def embed_question(self):
        return discord.Embed(
            title=f"\U0001f981 Quiz - Question {self.numero}/{self.total_questions}",
            description=self.question.question,
            color=discord.Color.blurple()
        )

    def ajouter_boutons_reponses(self):
        for choix in self.question.choix:
            bouton = discord.ui.Button(
                label=choix,
                style=discord.ButtonStyle.primary
            )

            async def action(clic, reponse=choix):
                await self.verify(reponse, clic)

            bouton.callback = action
            self.add_item(bouton)

    async def question_suivante(self, clic):
        if clic.user.id != self.joueur_id:
            embed = discord.Embed(
                title="Quiz r\u00e9serv\u00e9 au joueur",
                description="Lance /quiz pour jouer \u00e0 ton propre quiz.",
                color=discord.Color.orange()
            )
            await clic.response.send_message(embed=embed, ephemeral=True)
            return
        if not self.termine or self.is_finished() or not self.questions:
            embed = discord.Embed(
                title="Quiz indisponible",
                description="Cette question suivante n'est plus disponible.",
                color=discord.Color.orange()
            )
            await clic.response.send_message(embed=embed, ephemeral=True)
            return

        self.question = self.questions.pop(0)
        self.numero += 1
        self.termine = False
        self.clear_items()
        self.ajouter_boutons_reponses()
        await clic.response.edit_message(embed=self.embed_question(), view=self)

    async def verify(self, reponse, clic):
        if clic.user.id != self.joueur_id:
            embed = discord.Embed(
                title="Quiz r\u00e9serv\u00e9 au joueur",
                description="Lance /quiz pour jouer \u00e0 ton propre quiz.",
                color=discord.Color.orange()
            )
            await clic.response.send_message(embed=embed, ephemeral=True)
            return
        if self.termine or self.is_finished():
            embed = discord.Embed(
                title="Quiz indisponible",
                description="Ce quiz n'est plus disponible.",
                color=discord.Color.orange()
            )
            await clic.response.send_message(embed=embed, ephemeral=True)
            return

        self.termine = True
        if self.question.verifier_reponse(reponse):
            try:
                add_point(clic.user.id)
            except (OSError, ValueError):
                self.termine = False
                await clic.response.send_message(embed=discord.Embed(
                    title="Score indisponible",
                    description="Impossible d'enregistrer les points. Tu peux cliquer de nouveau pour reessayer.",
                    color=discord.Color.orange()
                ), ephemeral=True)
                return
            self.bonnes_reponses += 1
            embed = discord.Embed(
                title="\U0001f389 Bonne r\u00e9ponse !",
                description="Tu gagnes 10 points.",
                color=discord.Color.green()
            )
        else:
            embed = discord.Embed(
                title="Mauvaise r\u00e9ponse",
                description=f"La bonne r\u00e9ponse \u00e9tait **{self.question.reponse}**.",
                color=discord.Color.red()
            )
        for bouton in self.children:
            bouton.disabled = True
        if self.questions:
            suivante = discord.ui.Button(
                label="Question suivante",
                style=discord.ButtonStyle.success,
                emoji="\u27a1\ufe0f"
            )
            suivante.callback = self.question_suivante
            self.add_item(suivante)
        else:
            embed.set_footer(
                text=f"Quiz termin\u00e9 : {self.bonnes_reponses}/{self.total_questions} bonnes r\u00e9ponses, "
                     f"{self.bonnes_reponses * 10} points gagn\u00e9s."
            )
            self.stop()
        await clic.response.edit_message(embed=embed, view=self)

    async def on_timeout(self):
        self.termine = True
        for bouton in self.children:
            bouton.disabled = True
        if self.message is not None:
            embed = discord.Embed(
                title="Quiz termine",
                description="Temps \u00e9coul\u00e9 ! Relance /quiz pour rejouer.",
                color=discord.Color.orange()
            )
            try:
                await self.message.edit(embed=embed, view=self)
            except discord.HTTPException:
                pass



@bot.tree.command(name="score", description="Afficher le score du joueur")
async def score(interaction: discord.Interaction):
    scores = get_scores()
    points = scores.get(str(interaction.user.id), 0)
    embed = discord.Embed(
        title="\U0001f3c6 Ton score",
        description=f"{interaction.user.mention}, tu as **{points} points**.",
        color=discord.Color.gold()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="classement", description="Classement des joueurs")
async def classement(interaction: discord.Interaction):
    scores = get_scores()
    message = "Pas de scores pour le moment. Lance /quiz pour commencer \u00e0 jouer !"
    if scores:
        classement = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        message = "\n".join(
            f"{position}. <@{joueur}> : {points} points"
            for position, (joueur, points) in enumerate(classement[:5], 1)
        )
    embed = discord.Embed(
        title="\U0001f3c6 Classement de la savane",
        description=message,
        color=discord.Color.gold()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="aide", description="Afficher les commandes disponibles")
async def aide(interaction: discord.Interaction):
    embed = discord.Embed(
        title="\U0001f981 Aide",
        description="Voici les commandes disponibles :",
        color=discord.Color.blurple()
    )
    embed.add_field(name="/salut", value="Le bot te dit bonjour", inline=False)
    embed.add_field(name="/animal <nom>", value="Découvrir un animal", inline=False)
    embed.add_field(name="/quiz", value="Jouer à un quiz sur les animaux", inline=False)
    embed.add_field(name="/score", value="Afficher ton score actuel", inline=False)
    embed.add_field(name="/classement", value="Afficher le classement des joueurs", inline=False)
    embed.add_field(name="/animaux", value="Afficher tous les animaux", inline=False)
    embed.add_field(name="/animal_aleatoire", value="D\u00e9couvrir un animal au hasard", inline=False)
    embed.add_field(name="/favoris [nom]", value="Afficher, ajouter ou retirer un favori", inline=False)
    embed.add_field(name="/aide", value="Afficher cette aide", inline=False)
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        raise ValueError("Renseigne DISCORD_TOKEN dans le fichier main/.env.")
    bot.run(token)

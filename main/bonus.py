import json
import unicodedata
from pathlib import Path
import discord

FAVORITES_FILE = Path(__file__).with_name("favorites.json")



def setup_commands(bot, animals):
    @bot.tree.command(name="favoris", description="Afficher, ajouter ou retirer un favori")
    @discord.app_commands.rename(name="nom")
    async def favorites(interaction: discord.Interaction, name: str = None):
        name = "".join(
            character
            for character in unicodedata.normalize("NFD", (name or "").strip().lower())
            if not unicodedata.combining(character)
        )

        if name and name not in animals:
            await interaction.response.send_message(
                embed=discord.Embed(description=f"L'animal '{name}' n'existe pas dans la liste.", color=discord.Color.red()),
                ephemeral=True
            )
            return

        try:
            data = (
                json.loads(FAVORITES_FILE.read_text(encoding="utf-8"))
                if FAVORITES_FILE.exists() else {}
            )
            if not isinstance(data, dict):
                raise ValueError()

            user_favorites = data.setdefault(str(interaction.user.id), [])
            if not isinstance(user_favorites, list) or not all(
                isinstance(animal, str) for animal in user_favorites
            ):
                raise ValueError()

            if name:
                if name in user_favorites:
                    user_favorites.remove(name)
                else:
                    user_favorites.append(name)

                temporary_file = FAVORITES_FILE.with_suffix(".tmp")
                temporary_file.write_text(
                    json.dumps(data, indent=4),
                      encoding="utf-8"
                )
                temporary_file.replace(FAVORITES_FILE)
            message = "\n".join(
                animal.capitalize() for animal in user_favorites
            ) or "Aucun favori."

        except (OSError, ValueError):
            message = "Impossible de lire ou sauvegarder les favoris."

        await interaction.response.send_message(
            embed=discord.Embed(
                title="Tes favoris",
                description=message,
                color=discord.Color.gold()
            ),
            ephemeral=True
        )

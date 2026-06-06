import discord
from discord.ext import commands
import requests

# ================= BOT SETUP =================
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

API_URL = "http://127.0.0.1:5000"


# ================= APPLY SYSTEM =================

# ---------- MODAL ----------
class ApplyModal(discord.ui.Modal):

    def __init__(self, guild_id, category):
        super().__init__(title=category["label"])

        self.guild_id = guild_id
        self.category = category

        self.inputs = []

        for q in category.get("questions", [])[:5]:
            self.inputs.append(q)
            self.add_item(
                discord.ui.TextInput(
                    label=q[:45],
                    style=discord.TextStyle.paragraph,
                    required=True
                )
            )

    async def on_submit(self, interaction: discord.Interaction):

        answers = []
        for item in self.children:
            answers.append(f"**{item.label}**: {item.value}")

        # ================= SAVE TO API DATABASE =================
        try:
            requests.post(
                f"{API_URL}/applications/{self.guild_id}",
                json={
                    "user_id": interaction.user.id,
                    "user": str(interaction.user),
                    "category": self.category["label"],
                    "answers": answers,
                    "status": "pending"
                }
            )
        except:
            pass

        embed = discord.Embed(
            title="📩 New Application",
            description="\n".join(answers),
            color=discord.Color.orange()
        )

        embed.set_footer(text=f"User ID: {interaction.user.id}")

        view = ReviewView(interaction.user.id, self.category["label"])

        channel = interaction.guild.system_channel

        if channel:
            await channel.send(
                content=f"User: {interaction.user.mention}",
                embed=embed,
                view=view
            )

        await interaction.response.send_message(
            "✅ Application submitted!",
            ephemeral=True
        )


# ---------- REVIEW SYSTEM ----------
class ReviewView(discord.ui.View):

    def __init__(self, user_id, category):
        super().__init__(timeout=None)
        self.user_id = user_id
        self.category = category

    @discord.ui.button(label="✅ Accept", style=discord.ButtonStyle.green)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):

        # update DB status
        try:
            requests.post(
                f"{API_URL}/applications/update",
                json={
                    "user_id": self.user_id,
                    "status": "accepted"
                }
            )
        except:
            pass

        user = await interaction.client.fetch_user(self.user_id)

        try:
            await user.send(f"🎉 Your **{self.category}** application was ACCEPTED!")
        except:
            pass

        await interaction.response.send_message("Accepted ✔", ephemeral=True)

    @discord.ui.button(label="❌ Reject", style=discord.ButtonStyle.red)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):

        # update DB status
        try:
            requests.post(
                f"{API_URL}/applications/update",
                json={
                    "user_id": self.user_id,
                    "status": "rejected"
                }
            )
        except:
            pass

        user = await interaction.client.fetch_user(self.user_id)

        try:
            await user.send(f"❌ Your **{self.category}** application was REJECTED.")
        except:
            pass

        await interaction.response.send_message("Rejected ✔", ephemeral=True)


# ---------- DROPDOWN ----------
class ApplicationSelect(discord.ui.Select):

    def __init__(self, categories):

        self.categories = categories

        options = [
            discord.SelectOption(
                label=cat["label"],
                emoji=cat.get("emoji", "📝")
            )
            for cat in categories.values()
        ]

        super().__init__(
            placeholder="Select application category...",
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        selected = self.values[0]

        for cat in self.categories.values():
            if cat["label"] == selected:
                await interaction.response.send_modal(
                    ApplyModal(interaction.guild.id, cat)
                )
                return


# ---------- VIEW ----------
class ApplicationView(discord.ui.View):

    def __init__(self, categories):
        super().__init__(timeout=None)
        self.add_item(ApplicationSelect(categories))


# ---------- COMMAND ----------
@bot.command()
async def applypanel(ctx):

    try:
        r = requests.get(f"{API_URL}/apply/{ctx.guild.id}")
        data = r.json()
    except:
        return await ctx.send("❌ API not reachable")

    embed = discord.Embed(
        title="Application System",
        description="Select a category below",
        color=discord.Color.orange()
    )

    if not data:
        return await ctx.send(embed=embed)

    await ctx.send(embed=embed, view=ApplicationView(data))


# ================= READY =================
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


# ================= RUN =================
import os
from dotenv import load_dotenv

load_dotenv()

bot.run(os.getenv("BOT_TOKEN"))

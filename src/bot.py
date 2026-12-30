import discord
from discord.ext import commands
import re

from config import DISCORD_TOKEN
from ai import get_ai_response

# Configure Discord intents
intents = discord.Intents.default()
intents.message_content = True

# Initialize the Discord bot
bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

# Temporary conversation memory
# Keyed by Discord channel ID
conversation_history = {}

# Keep the most recent 12 messages per channel
MAX_HISTORY = 12


@bot.event
async def on_ready():
    print(f"Vegeta is online! Logged in as {bot.user}")


@bot.event
async def on_message(message):

    # Ignore messages sent by bots
    if message.author.bot:
        return

    # Only respond when Vegeta is mentioned
    if bot.user not in message.mentions:
        return

    # Remove Vegeta's mention from the message
    user_message = re.sub(
        rf"<@!?{bot.user.id}>",
        "",
        message.content
    ).strip()

    # Ignore empty messages
    if not user_message:
        await message.channel.send(
            "Hmph. Have you nothing worthwhile to say?"
        )
        return

    # Retrieve this channel's conversation history
    channel_id = message.channel.id

    if channel_id not in conversation_history:
        conversation_history[channel_id] = []

    history = conversation_history[channel_id]

    print(
    f"Received message from {message.author}: {user_message}",
    flush=True
	)

    # Generate an AI response
    async with message.channel.typing():
        try:
            response = await get_ai_response(
                user_message,
                history
            )

        except Exception as error:
            print(f"AI request failed: {error}")

            await message.channel.send(
                "Hmph. My thoughts are occupied. Try again shortly."
            )
            return 

    print(
    	f"Successfully generated response for {message.author}",
    	flush=True
	)

    # Save the conversation in temporary memory
    history.append({
        "role": "user",
        "content": user_message
    })

    history.append({
        "role": "assistant",
        "content": response
    })

    # Limit conversation history
    conversation_history[channel_id] = history[-MAX_HISTORY:]

    # Discord messages have a 2,000-character limit
    for i in range(0, len(response), 2000):
        await message.channel.send(response[i:i + 2000])


# Start the bot
bot.run(DISCORD_TOKEN)
import discord
from discord.ext import commands
from aiohttp import web
import re

from config import DISCORD_TOKEN
from ai import get_ai_response

# Configure Discord intents
intents = discord.Intents.default()
intents.message_content = True


class VegetaBot(commands.Bot):

    async def setup_hook(self):
        await super().setup_hook()

        app = web.Application()
        app.router.add_get("/channels", list_channels)
        app.router.add_post("/send", send_message)
        app.router.add_get("/messages", get_new_messages)

        self.api_runner = web.AppRunner(app)
        await self.api_runner.setup()

        site = web.TCPSite(
            self.api_runner,
            host="0.0.0.0",
            port=8765
        )

        await site.start()
        print("Vegeta console API is running on port 8765", flush=True)


bot = VegetaBot(
    command_prefix="!",
    intents=intents
)

# Temporary conversation memory
conversation_history = {}

# Keep the most recent 12 messages per channel
MAX_HISTORY = 12


def format_message(message):
    return {
        "id": str(message.id),
        "author": message.author.display_name,
        "content": message.content or "[Attachment or embed]",
        "timestamp": message.created_at.isoformat()
    }


async def list_channels(request):
    channels = []

    for guild in bot.guilds:
        for channel in guild.text_channels:
            channels.append({
                "server": guild.name,
                "channel": channel.name,
                "id": str(channel.id)
            })

    return web.json_response(channels)


async def send_message(request):
    try:
        data = await request.json()

        channel_id = int(data["channel_id"])
        content = str(data["message"]).strip()

        if not content:
            return web.json_response(
                {"error": "Message cannot be empty"},
                status=400
            )

        channel = bot.get_channel(channel_id)

        if channel is None:
            channel = await bot.fetch_channel(channel_id)

        if not hasattr(channel, "history"):
            return web.json_response(
                {"error": "This channel does not support message history"},
                status=400
            )

        # Retrieve the 10 messages preceding Vegeta's message
        previous_messages = []

        async for message in channel.history(limit=10):
            previous_messages.append(format_message(message))

        previous_messages.reverse()

        # Send the exact text supplied through the console
        sent_messages = []

        for i in range(0, len(content), 2000):
            message = await channel.send(content[i:i + 2000])
            sent_messages.append(format_message(message))

        last_message_id = sent_messages[-1]["id"]

        print(
            f"Console message sent to channel {channel_id}",
            flush=True
        )

        return web.json_response({
            "status": "success",
            "previous_messages": previous_messages,
            "sent_messages": sent_messages,
            "last_message_id": last_message_id
        })

    except Exception as error:
        print(f"Console API error: {error}", flush=True)

        return web.json_response(
            {"error": str(error)},
            status=500
        )


async def get_new_messages(request):
    try:
        channel_id = int(request.query["channel_id"])
        after_id = int(request.query["after_id"])

        channel = bot.get_channel(channel_id)

        if channel is None:
            channel = await bot.fetch_channel(channel_id)

        if not hasattr(channel, "history"):
            return web.json_response(
                {"error": "Invalid channel"},
                status=400
            )

        new_messages = []

        async for message in channel.history(
            limit=100,
            after=discord.Object(id=after_id),
            oldest_first=True
        ):
            new_messages.append(format_message(message))

        return web.json_response({
            "messages": new_messages
        })

    except Exception as error:
        print(f"Message polling error: {error}", flush=True)

        return web.json_response(
            {"error": str(error)},
            status=500
        )


@bot.event
async def on_ready():
    print(
        f"Vegeta is online! Logged in as {bot.user}",
        flush=True
    )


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
            print(f"AI request failed: {error}", flush=True)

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

    conversation_history[channel_id] = history[-MAX_HISTORY:]

    # Discord messages have a 2,000-character limit
    for i in range(0, len(response), 2000):
        await message.channel.send(response[i:i + 2000])


# Start the bot
bot.run(DISCORD_TOKEN)
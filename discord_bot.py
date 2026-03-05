import discord
from discord.ext import commands
import os

from firebase_admin import db

import utilities  # triggers config loading and Firebase init

ref = db.reference('/channels')
client = commands.Bot(command_prefix="$")


async def socket_receive(bot, data):
    """Send a socket message to all Discord channels in a room."""
    ref = db.reference('/channels')
    room_name = data["room"]
    room = ref.child(room_name).get()
    user = data["user"]
    for _, chnl_info in room.items():
        if "id" not in chnl_info:
            receiver = bot.get_channel(int(chnl_info["Channel"]))
            if receiver:
                await receiver.send("**" + str(user) + "**: " + data["msg"])


async def send_to_all(ctx, room_name):
    """Forward a message to all other channels in the room."""
    ref = db.reference('/channels')
    room = dict(ref.child(room_name).get())

    for _, chnl_info in room.items():
        if "id" in chnl_info:
            continue
        sender_chnl = str(ctx.channel.id)
        sender_gld = str(ctx.guild.id)
        if sender_chnl == str(chnl_info["Channel"]) and sender_gld == str(chnl_info["Guild"]):
            continue
        receiver = client.get_channel(int(chnl_info["Channel"]))
        if receiver:
            await receiver.send("**" + ctx.author.name + "**: " + ctx.content)


def check_in_room(channel, guild):
    """Check if a particular guild/channel is already in a room."""
    ref = db.reference('/channels')
    values = ref.get()
    if values is None:
        return -1
    for key, room in values.items():
        for _, data in room.items():
            if "id" in data:
                continue
            if str(channel) == str(data["Channel"]) and str(guild) == str(data["Guild"]):
                return key
    return -1


def join_room(name, channel, guild):
    channel_ = ref.child(str(name))
    channel_.push({"Guild": str(guild), "Channel": str(channel)})


@client.event
async def on_ready():
    print('We have logged in as {0.user}'.format(client))


@client.command()
async def ping(ctx):
    await ctx.send(f'pong! **{round(client.latency * 1000)}ms**.')


@client.command()
async def numrooms(ctx):
    ref = db.reference('/channels')
    values = ref.get()
    grammar_msg = "is 1 room" if len(values) == 1 else "are " + str(len(values)) + " rooms"
    await ctx.send("There " + grammar_msg + " available.")


@client.command()
async def joinroom(ctx, name):
    """Join an existing room."""
    read_channel = ref.child(str(name))
    if read_channel.get() is not None:
        rv = check_in_room(ctx.channel.id, ctx.guild.id)
        if rv != -1:
            await ctx.send("You are already part of room: **" + rv + "**. Please leave the room before creating or joining another one.")
            return
        join_room(name, ctx.channel.id, ctx.guild.id)
        await ctx.send("You have joined the room.")
    else:
        await ctx.send("Room **" + str(name) + "** is not found. Maybe try creating a room by that name?")


@client.command()
async def createroom(ctx, name):
    """Create a new room."""
    rv = check_in_room(ctx.channel.id, ctx.guild.id)
    if rv != -1:
        await ctx.send("You are already part of room: **" + rv + "**. Please leave the room before joining another one.")
        return

    read_channel = ref.child(str(name))
    if read_channel.get() is None:
        join_room(name, ctx.channel.id, ctx.guild.id)
        await ctx.send("Room **" + str(name) + "** was successfully created")
    else:
        await ctx.send("Room **" + str(name) + "** already exists. Consider joining this room or creating a room with a different name.")


@client.command()
async def status(ctx):
    rv = check_in_room(ctx.channel.id, ctx.guild.id)
    if rv == -1:
        await ctx.send("You are not connected to a room.")
        return
    await ctx.send("You are connected to room: **" + rv + "**")


@client.command()
async def leaveroom(ctx):
    rv = check_in_room(ctx.channel.id, ctx.guild.id)
    if rv == -1:
        await ctx.send("This channel is not in a room.")
        return
    ref = db.reference('/channels')
    rooms = dict(ref.child(rv).get())
    for name, room in rooms.items():
        if "id" in room:
            continue
        if str(room["Channel"]) == str(ctx.channel.id) and str(room["Guild"]) == str(ctx.guild.id):
            rooms.pop(name)
            await ctx.send("Successfully left room **" + str(rv) + "**")
            break
    if not rooms:
        ref.child(rv).delete()
        await ctx.send("Room: **" + str(rv) + "** was successfully deleted")
    ref.child(rv).set(rooms)


@client.command()
async def displayrooms(ctx):
    ref = db.reference('/channels')
    embed = discord.Embed(
        title="Rooms Available",
        color=discord.Color.blue()
    )
    if ref.get() is None:
        await ctx.send("No rooms have been created")
        return
    for room in ref.get():
        embed.add_field(name=f"`{room}`", value=f"`Active Channels: {len(ref.child(room).get())}`", inline=False)
    await ctx.send(embed=embed)


@client.event
async def on_message(ctx):
    msg_content = ctx.content
    if any(msg_content.lower().startswith("$" + c.name) for c in client.commands):
        await client.process_commands(ctx)
        return

    room_name = check_in_room(ctx.channel.id, ctx.guild.id)
    if ctx.author == client.user or room_name == -1:
        return

    await send_to_all(ctx, room_name)


def testing():
    return client


client.run(os.getenv("BOT_TOKEN"))

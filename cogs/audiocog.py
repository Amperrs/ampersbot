import asyncio
from lib.ytdlsource import YTDLSource
from discord.ext import commands
from discord.ext.commands import Bot, Cog, command, Context
from logging import DEBUG, ERROR, INFO, WARN
from lib import decorators, logging as mylogging
from discord import VoiceClient, VoiceState, Guild, Member


def log(message: str, level: int = DEBUG):
    mylogging.log(message, "AudioCog", level)
    

class AudioPlayer(Cog):
    

    STOPPED: int = 0
    PAUSED: int = 1
    PLAYING: int = 2


    def __init__(self, guild: Guild, loop: asyncio.AbstractEventLoop):
        
        self._gid: int = guild.id
        self._guild: Guild = guild
        self._source: YTDLSource = None
        self._state: int = AudioPlayer.STOPPED
        self._queue: list[str] = []
        self._loop: asyncio.AbstractEventLoop = loop
        self._skipping: bool = False


    @property
    def gid(self) -> int:
        return self._gid
    
    @property
    def guild(self) -> Guild:
        return self._guild
    
    @property
    def source(self) -> YTDLSource:
        return self._source
    @source.setter
    def source(self, value) -> YTDLSource:
        self._source = value
    
    @property
    def state(self) -> int:
        return self._state
    @state.setter
    def state(self, value: int):
        self._state = value

    @property
    def voice_client(self) -> VoiceClient:
        return self._guild.voice_client
    
    @property
    def is_playing(self) -> bool:
        return self._state == AudioPlayer.PLAYING
    
    @property
    def is_paused(self) -> bool:
        return self._state == AudioPlayer.PAUSED
    
    @property
    def is_stopped(self) -> bool:
        return self._state == AudioPlayer.STOPPED

    def play(self):
        """
            Plays the current source.
        """
        if self._source is None or self.voice_client is None: return
        self.voice_client.play(self._source, after = self.on_audio_completion)
        self._state = AudioPlayer.PLAYING

    def stop(self):
        if self.voice_client and self._state != AudioPlayer.STOPPED:
            self.voice_client.stop()
            self._source = None
            self._state = AudioPlayer.STOPPED

    def pause(self):
        if self.voice_client and self._state == AudioPlayer.PLAYING:
            self.voice_client.pause()
            self._state = AudioPlayer.PAUSED
    
    async def skip(self):
        if self.voice_client:
            self._skipping = True
            if self.state == AudioPlayer.PLAYING or self.state == AudioPlayer.PAUSED:
                self.stop()
            if len(self._queue):
                await self.queue_pop()
                self.play()
            self._skipping = False

    def queue_add(self, args: str):
        """
            Adds an item to the queue.
        """
        self._queue.append(args)

    async def queue_pop(self):
        """
            Set the source to the next queue item.
        """
        if not len(self._queue): return

        src = self._queue.pop(0)
        log(f"Now playing: {src}")
        self._source = await YTDLSource.from_url(src, stream = True)

    def on_audio_completion(self, error):
        if error:
            print("Audio error: ", error)
        
        if self._skipping: return

        if len(self._queue):
            future = asyncio.run_coroutine_threadsafe(self.queue_pop(), self._loop)
            def after_pop(_):
                if self.voice_client is not None:
                    self.play()
                    self._state = AudioPlayer.PLAYING
            future.add_done_callback(after_pop)
        else:
            self.stop()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False


class AudioCog(Cog):

    def __init__(self, bot: Bot):
        log("Initializing.")

        self.__cog_name__ = "AudioCog"
        self._bot: Bot = bot
        self._last_member = None
        self._players: dict[AudioPlayer] = {g.id: AudioPlayer(g, bot.loop) for g in bot.guilds}
        
        log("Initialization complete.")

    async def cog_unload(self):
        for vc in list(self._bot.voice_clients):
            await vc.disconnect(force = True)

    @command(name = "queue")
    async def queue_handler(self, ctx: Context, *, args = None):
        with self._players[ctx.guild.id] as player:
            queue_len: int = len(player._queue)
            if args:
                player.queue_add(args)
                await ctx.reply(f"Added to the queue. Your song is number: {queue_len + 1}")
            else:
                await ctx.reply(f"There is 1 item in the queue." if queue_len == 1 else f"There are {queue_len} items in the queue.")


    @command(name = "join")
    @commands.check(decorators.can_control_player)
    async def join_handler(self, ctx: Context):

        if ctx.author.voice:
            author_channel = ctx.author.voice.channel
            if ctx.voice_client: 
                if ctx.voice_client.channel.id != ctx.author.voice.channel.id: 
                    await ctx.voice_client.disconnect()
            await author_channel.connect()


    @command(name = "play")
    @commands.check(decorators.can_control_player)
    async def play_handler(self, ctx: Context, *, args = None):

        with self._players[ctx.guild.id] as player:

            try:

                if not ctx.voice_client:

                    chan = ctx.author.voice.channel
                    await chan.connect()

                match player._state:

                    case AudioPlayer.PLAYING:
                        if not args:
                            await ctx.reply("I am playing.")
                        else:
                            player.stop()
                            player._source = await YTDLSource.from_url(args, stream = True)
                            player.play()

                    case AudioPlayer.PAUSED:
                        player.play()

                    case AudioPlayer.STOPPED:
                        if not args:
                            await player.queue_pop()
                        else:
                            player.source = await YTDLSource.from_url(args, stream = True)
                        player.play()

            except Exception as e:
                await ctx.reply(f"error: {e}")


    @command(name = "pause")
    @commands.check(decorators.can_control_player)
    async def pause_handler(self, ctx: Context):
        self._players[ctx.guild.id].pause()


    @command(name = "stop")
    @commands.check(decorators.can_control_player)
    async def stop_handler(self, ctx: Context):
        self._players[ctx.guild.id].stop()

    @command(name = "skip")
    @commands.check(decorators.can_control_player)
    async def skip_handler(self, ctx: Context):
        await self._players[ctx.guild.id].skip()


    @command(name = "leave")
    @commands.check(decorators.can_control_player)
    async def leave_handler(self, ctx: Context):
        with self._players[ctx.guild.id] as player:
            player.stop()
            if player.voice_client: await player.voice_client.disconnect(force = True)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: Member, before: VoiceState, after: VoiceState):
        if before.channel:
            if before.channel.guild.voice_client:
                if before.channel == before.channel.guild.voice_client.channel:
                    if len(before.channel.members) == 1 and before.channel.guild.voice_client:
                        self._players[before.channel.guild.id].stop()
                        await before.channel.guild.voice_client.disconnect(force = True)


async def setup(bot: Bot):
    await bot.add_cog(AudioCog(bot))
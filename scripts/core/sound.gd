class_name Sound
extends RefCounted
## Plays effects and music by id. The players live under the root, so music goes on while
## screens change.

const VOICES: int = 8
const FADE_SECONDS: float = 0.8

static var _host: Node
static var _music: AudioStreamPlayer
static var _voices: Array[AudioStreamPlayer] = []
static var _next: int = 0
static var _playing: String = ""


static func play(id: String) -> void:
	if not _ready_to_play():
		return
	var voice := _voices[_next]
	_next = (_next + 1) % VOICES
	voice.stream = load("res://assets/sounds/%s.ogg" % id) as AudioStream
	# The players join the tree a moment after the first sound asks for them.
	voice.play.call_deferred()


## Changes the music. The same track again goes on where it is. An empty id stops it.
static func music(id: String) -> void:
	if id == _playing or not _ready_to_play():
		return
	_playing = id
	_music.stop()
	if id == "":
		return
	var stream := load("res://assets/music/%s.ogg" % id) as AudioStreamOggVorbis
	var loops: Dictionary = _loops()
	stream.loop = loops.has(id)
	stream.loop_offset = loops.get(id, 0.0)
	_music.stream = stream
	_music.play.call_deferred()


## How far the music has come, in seconds from the beginning of its file.
static func position() -> float:
	return _music.get_playback_position() if _ready_to_play() and _music.playing else 0.0


static func seek(seconds: float) -> void:
	if _ready_to_play() and _music.playing:
		_music.seek(seconds)


## Nothing at all is heard until it is taken back. What plays goes on, silently.
static func hush(on: bool) -> void:
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Master"), on)


static func playing() -> String:
	return _playing


static func _ready_to_play() -> bool:
	if is_instance_valid(_host):
		return true
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null or tree.root == null:
		return false
	_host = Node.new()
	_host.name = "Sound"
	_host.process_mode = Node.PROCESS_MODE_PAUSABLE
	_music = AudioStreamPlayer.new()
	_music.bus = "Music"
	_host.add_child(_music)
	_voices.clear()
	for i: int in VOICES:
		var voice := AudioStreamPlayer.new()
		voice.bus = "Effects"
		_voices.append(voice)
		_host.add_child(voice)
	tree.root.add_child.call_deferred(_host)
	return true


static func _loops() -> Dictionary:
	var file := FileAccess.get_file_as_string("res://assets/music/loops.json")
	var data: Variant = JSON.parse_string(file)
	return data as Dictionary if data is Dictionary else {}

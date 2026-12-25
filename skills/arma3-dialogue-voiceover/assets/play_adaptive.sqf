/*
 * Run locally: [speaker, cfgSoundNear, cfgSoundRadio, duration] execVM "voice\play_adaptive.sqf";
 * Both CfgSounds classes must use the same source performance and duration.
 */
params ["_speaker", "_nearSound", "_radioSound", "_duration", ["_enterNear", 8], ["_leaveNear", 12]];
if (!hasInterface || {_duration <= 0} || {_enterNear >= _leaveNear}) exitWith {};

private _startedAt = time;
private _listenerNear = !isNull player && {alive _speaker} && {player distance _speaker <= _enterNear};
private _playSegment = {
    params ["_near", "_offset"];
    if (_near) then {
        _speaker say3D [_nearSound, _leaveNear * 3, 1, true, _offset, false]
    } else {
        playSound [_radioSound, true, _offset]
    }
};
private _soundSource = [_listenerNear, 0] call _playSegment;

while {time - _startedAt < _duration - 0.25} do {
    sleep 0.1;
    private _offset = time - _startedAt;
    if (_offset >= _duration - 0.25) exitWith {};
    private _threshold = [_enterNear, _leaveNear] select _listenerNear;
    private _nowNear = !isNull player && {alive _speaker} && {player distance _speaker <= _threshold};
    if (_nowNear isNotEqualTo _listenerNear) then {
        if (!isNull _soundSource) then {deleteVehicle _soundSource};
        _listenerNear = _nowNear;
        _soundSource = [_listenerNear, _offset] call _playSegment;
    };
};

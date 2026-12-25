# Playback and PBO checks

For mission-owned sound, merge classes into the mission's existing `CfgSounds` in `description.ext`. Use a unique class for each clip or shared clip. Start with a path relative to the mission root, such as `voice\cue_001.ogg`. In the tested campaign addon, including the full campaign directory in this field made Arma prepend the mission root a second time.

```cpp
class CfgSounds
{
    sounds[] = {};
    class MyMission_Cue001
    {
        name = "";
        sound[] = {"voice\cue_001.ogg", 1, 1, 30};
        titles[] = {};
    };
};
```

```sqf
guide sideChat "Can you hear me?";
if (hasInterface) then {
    guide say3D ["MyMission_Cue001", 30, 1];
};
```

Use `say3D` for a local conversation and a suitable listener or radio channel for remote dialogue. `playSound` can play the same class non-positionally on a listener, but does not add radio filtering. For multiplayer, place playback and captions on intended clients exactly once and review JIP behavior. Preserve an existing radio or conversation system if it already handles this routing.

When packing a campaign addon, confirm the episode's `description.ext` and each final OGG appear at the expected paths inside the PBO. A missing-file message in the RPT identifies the path Arma actually attempted. If it contains the mission path twice, correct the sound entry and repack. If the entry is absent, check packer inclusion rules for OGG and the selected source directory. Restart the mission so previously fired triggers run again.

- [Bohemia: CfgSounds](https://community.bistudio.com/wiki/Arma_3:_Sound:_CfgSounds)
- [Bohemia: say3D](https://community.bistudio.com/wiki/say3D)
- [Bohemia: playSound](https://community.bistudio.com/wiki/playSound)

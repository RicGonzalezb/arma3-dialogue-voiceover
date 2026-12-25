# Fictional radio check scene

Use this as a pattern when adding a scene to an existing mission. It is a source example, not a complete Eden scenario. Assign two Eden units the variables `fieldTech` and `stationTech`. Record each caption from `radio_check.sqf` and export mono OGG Vorbis files to `voice/field_check.ogg` and `voice/station_reply.ogg`. Merge the two classes from `description.ext` into your mission configuration and copy the SQF script into the mission.

Set the Eden trigger activation to `[] execVM "radio_check.sqf";`. The example waits 2.8 seconds between the local line and the remote reply. Measure the first recording and adjust the sleep before testing. The example plays on the client executing the script and is intended for single player.

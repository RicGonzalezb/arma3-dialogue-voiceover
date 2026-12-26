// Assign stationTech and player compatible radios in Eden for this test.
if (!hasInterface || {isNull player} || {!alive stationTech}) exitWith {};
stationTech kbAddTopic ["RadioCheckNative", "native_check.bikb"];

stationTech kbTell [player, "RadioCheckNative", "Check", false];
// Adjust the gap to allow movement after the first clip ends.
sleep 10;
stationTech kbTell [player, "RadioCheckNative", "Check", false];

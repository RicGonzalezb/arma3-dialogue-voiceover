if (!hasInterface) exitWith {};

fieldTech sideChat "Field team to station. Can you hear me?";
fieldTech say3D ["RadioCheck_Field", 30, 1];

sleep 2.8;
stationTech sideChat "Loud and clear. Your signal is steady.";
playSound "RadioCheck_Station";

function drifter:status/build
function drifter:status/rules with storage drifter:tmp st
tellraw @s [{text:"  ",color:"gray"},{text:"[Edit settings]",color:"gold",click_event:{action:"run_command",command:"/function drifter:settings"}},{text:"  "},{text:"[Teleport me]",color:"aqua",click_event:{action:"run_command",command:"/function drifter:teleport"}}]

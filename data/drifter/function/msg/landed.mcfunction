title @s times 10 60 20
$title @s subtitle {"text":"X $(fx)   Z $(fz)","color":"gray"}
$title @s title {"text":"$(title)","color":"aqua"}
$tellraw @s [{"text":"Drifter ","color":"aqua"},{"text":"You landed at ","color":"gray"},{"text":"$(fx) $(fy) $(fz)","color":"white","underlined":true,"clickEvent":{"action":"copy_to_clipboard","value":"$(x) $(y) $(z)"},"hoverEvent":{"action":"show_text","contents":"Click to copy"}}]

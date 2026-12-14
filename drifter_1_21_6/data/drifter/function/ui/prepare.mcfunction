# Mark the current values as the dialog's starting values
execute store result storage drifter:ui settings.inputs[0].options[0].initial byte 1 if score #mode drifter.cfg matches 0
execute store result storage drifter:ui settings.inputs[0].options[1].initial byte 1 if score #mode drifter.cfg matches 1
execute store result storage drifter:ui settings.inputs[1].options[0].initial byte 1 if score #radius drifter.cfg matches 0
execute store result storage drifter:ui settings.inputs[1].options[1].initial byte 1 if score #radius drifter.cfg matches 10000000
execute store result storage drifter:ui settings.inputs[1].options[2].initial byte 1 if score #radius drifter.cfg matches 5000000
execute store result storage drifter:ui settings.inputs[1].options[3].initial byte 1 if score #radius drifter.cfg matches 1000000
execute store result storage drifter:ui settings.inputs[1].options[4].initial byte 1 if score #radius drifter.cfg matches 500000
execute store result storage drifter:ui settings.inputs[1].options[5].initial byte 1 if score #radius drifter.cfg matches 100000
execute store result storage drifter:ui settings.inputs[1].options[6].initial byte 1 if score #radius drifter.cfg matches 25000
execute store result storage drifter:ui settings.inputs[1].options[7].initial byte 1 if score #radius drifter.cfg matches 10000
execute store result storage drifter:ui settings.inputs[1].options[8].initial byte 1 unless score #radius drifter.cfg matches 0 unless score #radius drifter.cfg matches 10000000 unless score #radius drifter.cfg matches 5000000 unless score #radius drifter.cfg matches 1000000 unless score #radius drifter.cfg matches 500000 unless score #radius drifter.cfg matches 100000 unless score #radius drifter.cfg matches 25000 unless score #radius drifter.cfg matches 10000
execute store result storage drifter:ui settings.inputs[2].initial int 1 run scoreboard players get #near drifter.cfg
execute store result storage drifter:ui settings.inputs[3].initial int 1 run scoreboard players get #protect drifter.cfg
execute store result storage drifter:ui settings.inputs[4].initial byte 1 run scoreboard players get #join drifter.cfg
execute store result storage drifter:ui settings.inputs[5].initial byte 1 run scoreboard players get #beds drifter.cfg
execute store result storage drifter:ui settings.inputs[6].initial byte 1 run scoreboard players get #shuffle drifter.cfg
execute store result storage drifter:ui settings.inputs[7].initial byte 1 run scoreboard players get #coords drifter.cfg

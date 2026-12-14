execute in minecraft:overworld store result score #half drifter.v run worldborder get
scoreboard players operation #half drifter.v /= #2 drifter.v
scoreboard players operation #n drifter.v = #half drifter.v
function drifter:util/fmt
data modify storage drifter:tmp st.half set from storage drifter:tmp out
scoreboard players operation #n drifter.v = #radius drifter.cfg
function drifter:util/fmt
data modify storage drifter:tmp st.radius set from storage drifter:tmp out
scoreboard players operation #n drifter.v = #near drifter.cfg
function drifter:util/fmt
data modify storage drifter:tmp st.near set from storage drifter:tmp out
execute store result storage drifter:tmp st.protect int 1 run scoreboard players get #protect drifter.cfg
scoreboard players operation #n drifter.v = #cx drifter.cfg
function drifter:util/fmt
data modify storage drifter:tmp st.cx set from storage drifter:tmp out
scoreboard players operation #n drifter.v = #cz drifter.cfg
function drifter:util/fmt
data modify storage drifter:tmp st.cz set from storage drifter:tmp out

data modify storage drifter:tmp st.where set value "anywhere inside the world border"
execute if score #radius drifter.cfg matches 1.. run function drifter:status/where_radius with storage drifter:tmp st
execute if score #mode drifter.cfg matches 1 run function drifter:status/where_near with storage drifter:tmp st

data modify storage drifter:tmp st.s_join set value "off"
execute if score #join drifter.cfg matches 1 run data modify storage drifter:tmp st.s_join set value "on"
data modify storage drifter:tmp st.s_beds set value "always drift"
execute if score #beds drifter.cfg matches 1 run data modify storage drifter:tmp st.s_beds set value "keep you there"
data modify storage drifter:tmp st.s_mode set value "anywhere in the world area"
execute if score #mode drifter.cfg matches 1 run data modify storage drifter:tmp st.s_mode set value "near where they died"
data modify storage drifter:tmp st.area set value "the whole world border"
execute if score #radius drifter.cfg matches 1.. run function drifter:status/area with storage drifter:tmp st
data modify storage drifter:tmp st.s_coords set value "off"
execute if score #coords drifter.cfg matches 1 run data modify storage drifter:tmp st.s_coords set value "on"
data modify storage drifter:tmp st.s_shuffle set value "off"
execute if score #shuffle drifter.cfg matches 1 run data modify storage drifter:tmp st.s_shuffle set value "ON: one death moves everyone"

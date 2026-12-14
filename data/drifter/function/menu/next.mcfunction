# Values the buttons switch to
execute store result storage drifter:tmp st.n_mode int 1 if score #mode drifter.cfg matches 0
execute store result storage drifter:tmp st.n_join byte 1 if score #join drifter.cfg matches 0
execute store result storage drifter:tmp st.n_beds byte 1 if score #beds drifter.cfg matches 0
execute store result storage drifter:tmp st.n_shuffle byte 1 if score #shuffle drifter.cfg matches 0
execute store result storage drifter:tmp st.n_coords byte 1 if score #coords drifter.cfg matches 0
data modify storage drifter:tmp st.n_radius set value 0
execute if score #radius drifter.cfg matches 0 run data modify storage drifter:tmp st.n_radius set value 10000000
execute if score #radius drifter.cfg matches 10000000 run data modify storage drifter:tmp st.n_radius set value 5000000
execute if score #radius drifter.cfg matches 5000000 run data modify storage drifter:tmp st.n_radius set value 1000000
execute if score #radius drifter.cfg matches 1000000 run data modify storage drifter:tmp st.n_radius set value 500000
execute if score #radius drifter.cfg matches 500000 run data modify storage drifter:tmp st.n_radius set value 100000
execute if score #radius drifter.cfg matches 100000 run data modify storage drifter:tmp st.n_radius set value 25000
execute if score #radius drifter.cfg matches 25000 run data modify storage drifter:tmp st.n_radius set value 10000
execute if score #radius drifter.cfg matches 10000 run data modify storage drifter:tmp st.n_radius set value 0
scoreboard players operation #t drifter.v = #near drifter.cfg
scoreboard players add #t drifter.v 500
execute if score #t drifter.v matches 25001.. run scoreboard players set #t drifter.v 25000
execute store result storage drifter:tmp st.near_up int 1 run scoreboard players get #t drifter.v
scoreboard players operation #t drifter.v = #near drifter.cfg
scoreboard players remove #t drifter.v 500
execute if score #t drifter.v matches ..499 run scoreboard players set #t drifter.v 500
execute store result storage drifter:tmp st.near_dn int 1 run scoreboard players get #t drifter.v
scoreboard players operation #t drifter.v = #protect drifter.cfg
scoreboard players add #t drifter.v 5
execute if score #t drifter.v matches 61.. run scoreboard players set #t drifter.v 60
execute store result storage drifter:tmp st.prot_up int 1 run scoreboard players get #t drifter.v
scoreboard players operation #t drifter.v = #protect drifter.cfg
scoreboard players remove #t drifter.v 5
execute if score #t drifter.v matches ..-1 run scoreboard players set #t drifter.v 0
execute store result storage drifter:tmp st.prot_dn int 1 run scoreboard players get #t drifter.v

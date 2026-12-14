execute store result score #mode drifter.cfg run data get storage drifter:config mode
execute store result score #radius drifter.cfg run data get storage drifter:config radius
execute store result score #near drifter.cfg run data get storage drifter:config near
execute store result score #protect drifter.cfg run data get storage drifter:config protect
execute store result score #join drifter.cfg run data get storage drifter:config join
execute store result score #beds drifter.cfg run data get storage drifter:config beds
execute store result score #shuffle drifter.cfg run data get storage drifter:config shuffle
execute store result score #coords drifter.cfg run data get storage drifter:config coords
execute store result score #cx drifter.cfg run data get storage drifter:config cx
execute store result score #cz drifter.cfg run data get storage drifter:config cz

# Keep values sane, whatever was typed into storage by hand
execute unless score #mode drifter.cfg matches 0..1 run scoreboard players set #mode drifter.cfg 0
execute if score #radius drifter.cfg matches ..-1 run scoreboard players set #radius drifter.cfg 0
execute if score #near drifter.cfg matches ..499 run scoreboard players set #near drifter.cfg 500
execute unless score #protect drifter.cfg matches 0..600 run scoreboard players set #protect drifter.cfg 10

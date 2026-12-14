# Used by the chat menu: /function drifter:config/set {key:'near',value:3000}
$data modify storage drifter:config $(key) set value $(value)
function drifter:config/sync
function drifter:menu

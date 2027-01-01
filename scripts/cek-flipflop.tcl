set_param general.maxThreads 4
read_verilog -sv [concat [glob src/*.sv] fpga/basys3_top.sv]
read_xdc fpga/basys3.xdc
synth_design -top basys3_top -part xc7a35tcpg236-1
proc n {tag} { puts "CEK $tag FF core: [llength [get_cells -hier -filter {IS_SEQUENTIAL && NAME =~ u_core/*}]]" }
n sintesis
puts "CEK led: [lsort [get_cells -hier -filter {IS_SEQUENTIAL && NAME =~ *led*}]]"
opt_design
n opt
puts "CEK led: [lsort [get_cells -hier -filter {IS_SEQUENTIAL && NAME =~ *led*}]]"
puts "CEK lopt: [llength [get_cells -hier -filter {IS_SEQUENTIAL && NAME =~ *lopt*}]]"

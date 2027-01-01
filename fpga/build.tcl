# vivado -mode batch -source fpga/build.tcl   (dari folder proyek)
set out build_fpga
file mkdir $out
set_param general.maxThreads 4
read_verilog -sv [concat [glob src/*.sv] fpga/basys3_top.sv]
read_xdc fpga/basys3.xdc
synth_design -top basys3_top -part xc7a35tcpg236-1
opt_design
place_design
route_design
report_utilization -hierarchical -file $out/utilization_hier.rpt
report_utilization -file $out/utilization.rpt
report_timing_summary -file $out/timing_summary.rpt
report_timing -max_paths 3 -file $out/critical_path.rpt
report_power -file $out/power.rpt
report_drc -file $out/drc.rpt
write_bitstream -force $out/reaction_timer.bit
set wns [get_property SLACK [get_timing_paths -max_paths 1 -setup]]
puts "HASIL WNS=$wns ns"

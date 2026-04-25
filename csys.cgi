# Sub Get City #
sub get_city {
	open(IN,"$citydir\/$port\.dat") || &check_city;
	$cityline = <IN>;
	close(IN);
	if ($no_city) { return }
	if (!$cityline) { &error("City file ì«Ç›Ç±Ç›ÉGÉâÅ[") }
	($owner,$owname,$cname,$chp,$cmoney,$cload,$cship,$citem,$cintro,$crate,$csell,$buyer) = split(/<>/,$cityline);
}

# Sub Set City #
sub set_city {
	$cityline = join('<>',$owner,$owname,$cname,$chp,$cmoney,$cload,$cship,$citem,$cintro,$crate,$csell,$buyer);
	&write_dat("$citydir\/$port\.dat",$cityline);
}

# Sub Check City #
sub check_city {
	$no_city = 1;
}

1;
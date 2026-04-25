# Sub Shipyard #
sub shipyard {
	if ($F{'yard'} == 1) { &yard_buy; return }
	if ($F{'yard'} == 2) { &yard_sell; return }
	if ($F{'yard'} == 3) { &yard_rep; return }
	if ($F{'yard'} == 4) { &bar_meet; return }
print <<YARD;
スペースドック<br><form method=$method action=$seacgi>
<input type=hidden name=id value="$F{'id'}">
<input type=hidden name=ps value="$F{'ps'}">
<input type=hidden name=mode value="play">
<input type=hidden name=yard value="1">
<input type=submit value="購入" class=button>
</form><form method=$method action=$seacgi>
<input type=hidden name=id value="$F{'id'}">
<input type=hidden name=ps value="$F{'ps'}">
<input type=hidden name=mode value="play">
<input type=hidden name=yard value="2">
<input type=submit value="売却" class=button>
</form><form method=$method action=$seacgi>
<input type=hidden name=id value="$F{'id'}">
<input type=hidden name=ps value="$F{'ps'}">
<input type=hidden name=mode value="play">
<input type=hidden name=yard value="3">
<input type=submit value="修理" class=button></form>
<form method=$method action=$seacgi>
<input type=hidden name=id value="$F{'id'}">
<input type=hidden name=ps value="$F{'ps'}">
<input type=hidden name=mode value="play">
<input type=hidden name=yard value="4">
<input type=submit value="補給" class=button></form>
YARD
}

# Sub Buy Yard #

sub yard_buy {
	my @yardline = &open_dat("$datadir/$yarddat");
	&form_table('up','100%',1);
	&reload;

	print qq|造船所：購入　　|;
	&submit_button;
	print qq|<tr><td align=left>\n|;
	foreach (0 .. $#yardline) {
		($goods,$kind,$goods_img,$sale_area,$sale_port,$volume,$ship_hp,$knot,$price,$sat,$def)
		= split(/<>/,$yardline[$_]);
		if ($sale_area =~ /$area/ || $sale_port =~ /$port/) {
			$checked = !$first ? ' checked' : '';
			$first = 1;
			&price_up;
			print qq|<input type=radio name=goods value="$_"$checked>|;
			print qq|<img src="$img/$goods_img" height=15>$goods：<BR>$price G<br>|;
			if ($kind == 1) {
				print qq|攻撃力：$sat 防御力：$def <br>積載：$volume 耐久：$ship_hp <br>速度：$knot<br>\n|;
			}
			elsif ($kind == 2) {
				print qq|戦闘力＋$volume<br>\n|;
			}
			elsif ($kind == 3) {
				print qq|指揮力＋$volume<br>\n|;
			}
			elsif ($kind == 4) {
				print qq|航海力＋$volume<br>\n|;
			}
		}
	}
	print qq|<input type=hidden name=yard value="1"><input type=hidden name=mode value="buy_ship">\n|;
	&id_ps;
	&form_table('down');
}

# Sub Price Up #
sub price_up {
	if ($kind == 2 || $kind == 3 || $kind ==4) {
		my $rate = $atk + $cmd + $nav;
		$price = int($price * exp($rate * 0.02 - 3))
	}
}

# Sub Buy Ship #
sub buy_ship {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	&get_port($area,$port);
	&ship_data;
	my @yardline = &open_dat("$datadir/$yarddat");
	($goods,$kind,$goods_img,$sale_area,$sale_port,$volume,$ship_hp,$knot,$price,$sat,$def)
	 = split(/<>/, $yardline[$F{'goods'}] );
	if ( $sale_area !~ /$area/ && $sale_port !~ /$port/ ) { &play("不正です"); exit }
	&price_up;
	if ( $money < $price ) { &play("資金が足りません"); exit }
	if ( $#ship_ind == 16 && $kind == 1 ) { &play("これ以上船は買えません"); exit}
	if ( $kind == 1 && $#ship_ind < 16 ) {
		push(@ship_ind , "$goods_img,$sat,$def,$volume,$ship_hp,$knot,$goods");
		&msg("$goodsを買いました");
		&add_record("$goodsを $priceで 購入")
	}
	elsif ( $kind == 2 ) {
		if ($atk >= $atk_limit) { &play("これ以上は無理です"); exit }
		$atk += $volume;
		&msg("武装しました");
		&add_record("戦闘力 + $volume")
	}
	elsif ( $kind == 3 ) {
		if ($cmd >= $cmd_limit) { &play("これ以上は無理です"); exit }
		$cmd += $volume;
		&msg("指揮力が高まりました");
		&add_record("指揮力 + $volume")
	}
	elsif ( $kind == 4 ) {
		if ($nav >= $nav_limit) { &play("これ以上は無理です"); exit }
		$nav += $volume;
		&msg("航海力が高まりました");
		&add_record("航海力 + $volume")
	}
	$action = '';
	$money -= $price;
	&play;
}

# Sub Yard Sell #
sub yard_sell {
	if ( $#ship_ind < 0) { print qq|船がありません|; &return_button; return }
	my @yardline = &open_dat("$datadir/$yarddat");
	&form_table('up','100%',1);
	&reload;
	print qq|造船所：売却　　|;
	&submit_button;
	print qq|</td></tr><tr><td align=left>\n|;
	for ($i = 0; $i <= $#ship_ind; $i++) {
		($price) = map{ (split(/<>/))[8] } grep {$ship[$i][6] eq (split(/<>/,$_))[0]} @yardline;
		$price = int($price / 2);
		$checked = $i == 0 ? ' checked' : '';
		print qq|<input type=radio name=goods value="$i"$checked>|;
		print qq|$ship[$i][6]：$price G<br>\n|;
		print qq|攻撃力：$ship[$i][1] 防御力：$ship[$i][2] <br>積載：$ship[$i][3] 耐久：$ship[$i][4] <br>速度：$ship[$i][5] <br>|;
	}
	print qq|<input type=hidden name=yard value="2"><input type=hidden name=mode value="sell_ship">\n|;
	&id_ps;
	&form_table('down');
}

# Sub Sell Ship #
sub sell_ship {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	&ship_data;
	&fleet;
	&load_data;
	if ( ($total - $total_load - $food - $sailor - $ship[$F{'goods'}][3]) < 0 ) {
		&play("残積荷が足りません");
		return
	}
	$action = '';
	my @yardline = &open_dat("$datadir/$yarddat");
	($price) = map{ (split(/<>/))[8] } grep {$ship[$F{'goods'}][6] eq (split(/<>/,$_))[0]} @yardline;
	splice(@ship_ind , $F{'goods'} ,1);
	my $upmoney = int($price / 2);
	$money += $upmoney;
	&msg("$ship[$F{'goods'}][6]を売却しました");
	&add_record("$ship[$F{'goods'}][6]を $upmoneyで 売却");
	&play;
}

# Sub Yard Repair #
sub yard_rep {
	if ( $#ship_ind < 0) { print qq|船がありません|; &return_button; return }
	my @yardline = &open_dat("$datadir/$yarddat");
	&form_table('up','100%',1);
	&reload;
	print qq|造船所：修理　　|;
	&submit_button;
	print qq|</td></tr><tr><td align=left>\n|;
	for ($i = 0; $i <= $#ship_ind; $i++) {
		($max_hp,$price) = map{ (split(/<>/))[6,8] } grep {$ship[$i][6] eq (split(/<>/,$_))[0]} @yardline;
		if (!$max_hp) { $max_hp = $ship[$F{'goods'}][3] * 0.2; $price = $ship[$F{'goods'}][1] * 10000; }
		if ($max_hp <= $ship[$i][4]) { next }
		$price = int($price * 0.03 / ($ship[$i][4] / $max_hp));
		if ($ship[$i][3] > 500) { $down = $ship[$i][3] - 20 }
		elsif ($ship[$i][3] > 100) { $down = $ship[$i][3] - 10 }
		else { $down = $ship[$i][3] }
		$checked = !$f ? ' checked' : '';
		$f = 1;
		print qq|<input type=radio name=goods value="$i"$checked>|;
		print qq|$ship[$i][6]：$price G<br>\n|;
		print qq|[積載：$ship[$i][3] 耐久：$ship[$i][4] 速度：$ship[$i][5]]<br>|;
		print qq|修理後　[積載：$down 耐久：$max_hp]<br>|;
	}
	print qq|修理できる船はありません<input type=hidden name=mode value="play">\n| if !$f;
	print qq|<input type=hidden name=yard value="3"><input type=hidden name=mode value="rep_ship">\n| if $f;
	&id_ps;
	&form_table('down');
}

# Sub Repair Ship #
sub rep_ship {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	&ship_data;
	&fleet;
	&load_data;
	my @yardline = &open_dat("$datadir/$yarddat");
	($max_hp,$price) = map{ (split(/<>/))[6,8] } grep {$ship[$F{'goods'}][6] eq (split(/<>/,$_))[0]} @yardline;
	if (!$max_hp) { $max_hp = $ship[$F{'goods'}][3] * 0.2; $price = $ship[$F{'goods'}][1] * 10000; }
	$price = int($price * 0.03 / ($ship[$F{'goods'}][4] / $max_hp));
	if ( $money < $price ) { &play("資金が足りません"); exit }
	if ($ship[$F{'goods'}][3] > 500) { $down = 20 }
	elsif ($ship[$F{'goods'}][3] > 100) { $down = 10 }
	if ( ($total - $total_load - $food - $sailor - $down) < 0 ) {
		&play("残積荷が足りません");
		return
	}
	$action = '';
	$ship[$F{'goods'}][3] = $ship[$F{'goods'}][3] - $down;
	splice(@ship_ind , $F{'goods'} ,1 ,"$ship[$F{'goods'}][0],$ship[$F{'goods'}][1],$ship[$F{'goods'}][2],$ship[$F{'goods'}][3],$max_hp,$ship[$F{'goods'}][5],$ship[$F{'goods'}][6]");
	$money -= $price;
	&msg("$ship[$F{'goods'}][6]を修理しました");
	&add_record("$ship[$F{'goods'}][6]を $priceで 修理");
	&play;
}

# Sub Bar #
sub bar_meet {
	if ($F{'ad'}) { &ad_dis; return }
	&get_all_users;
	&form_table('up','100%',1);
	&reload;
	print qq|補給　　|;
	&submit_button;
	print qq|</td></tr><tr><td align=left>\n|;
	$p_sail = int($pay * (100 - &level($pexp))/100);
print <<BAR;
	<input type=radio name=goods value="1" checked>リフレクトシールド装着<br>　　(１ＲＳ当たり$p_sail G)<br>
	<input type=radio name=goods value="2">リフレクトシールド装脱<br>
	<input type=radio name=goods value="3">シップエナジー購入：$f_price G<br>
	<input type=radio name=goods value="4">シップエナジー破棄<br>
	<div align=right>取り扱い数：<input type=text name=quan size=10></div>
	<input type=hidden name=mode value="bar_trade">
BAR
	print qq|</td></tr></table>\n|;
	&id_ps;
	&form_table('down');
}

1;
@sp_ship = ("battleship1.gif<>15<>2<>450<>350<>6.5<>ビスマルク<>58000<>1",
	    "cargo1.gif<>5<>3<>550<>200<>7<>エンジェル<>58000<>1",
	    "val.gif<>30<>8<>1<>50<>3<>ワルキューレⅡ<>36000<>2",
	    "arcadia1.gif<>20<>4<>850<>400<>8.5<>エルドラド<>289000<>4",
	    "galactica1.gif<>17<>3<>1000<>500<>6.5<>ペガサス<>400000<>8",
	    "destroy.gif<>25<>2<>3000<>1500<>7<>トライスター<>20000000<>10",
	    "britania.gif<>10<>2<>500<>500<>24<>ブリタニア<>20000000<>10",
            "bigviper.gif<>13<>3<>800<>800<>40<>量産型ハイラトラーⅡ<>30000000<>15",
            "bigviper.gif<>15<>4<>1000<>1000<>48<>ハイラトラーⅡ<>40000000<>20",
            "britania.gif<>18<>2<>2800<>1300<>40<>量産型ブリタニアⅡ<>50000000<>25",
            "britania.gif<>20<>3<>3000<>1500<>48<>ブリタニアⅡ<>60000000<>30",
	    "odin.gif<>27<>4<>4000<>2500<>20<>量産型オーディン<>1000000000<>35",
	    "arcadia1.gif<>65<>4<>3500<>800<>38<>エルドラド海賊仕様<>50000000000<>40",
	    "destroy.gif<>60<>5<>5000<>2500<>28<>トライスターZwei<>50000000000<>40",
	    "odin.gif<>30<>5<>5000<>5000<>24<>オーディン<>100000000000<>45",
            "odin.gif<>50<>6<>5000<>5000<>48<>オーディンⅡ<>200000000000<>50",
	    "odin.gif<>75<>8<>7500<>7500<>48<>オーディンⅡ改<>500000000000<>80",);




$min_demand = 30000;

# Sub City Trade Dis #
sub ctrade_dis {
	&form_table('up','100%',1);
	&reload;
print <<CTUP;
港町「$cname」($owname支配下)</td></tr><tr><td align=left>
積荷購入：<br>
CTUP
	&reload;
	my @city_goods = split(/△/,$cload);
	foreach (0 .. $#city_goods) {
		($goods,$crest,$price) = split(/,/,$city_goods[$_]);
		$checked = $_ == 0 ? ' checked' : '';
		print qq|<input type=radio name=cgoods value="$_"$checked>|;
		print qq|$goods：$price G (在庫：$crest)<br>\n|;
	}
	&id_ps;
print <<CTMD;
<div align=right>購入量：<input type=text name=quan class=text size=10><br>
<input type=hidden name=mode value="ctrade_trade">
<input type=submit value="$sub_lbl" class=button></div></form><br>
<form method=$method action=$seacgi>
船購入：<br>
CTMD
	&reload;
	my @city_ship = split(/△/,$cship);
	foreach (0 .. $#city_ship) {
		($shipimg, $shipsat,$shipdef,$shipquan,$shiphp,$shipvec,$shipname,$price) = split(/,/,$city_ship[$_]);
		$checked = $_ == 0 ? ' checked' : '';
		print qq|<input type=radio name=cship value="$_"$checked>|;
		print qq|<img src="$img/$shipimg" height=15>$shipname：$price G<br>|;
		print qq|[攻撃力：$shipsat 防御力：$shipdef <br>積載：$shipquan 耐久：$shiphp <br>速度：$shipvec]<br>\n|;
	}
	if (($adven + $piracy + $trade) > $min_demand) {
		print qq|<br>★ハイスペックシップ★<br>\n|;
		foreach (0 .. $#sp_ship) {
			($shipimg, $shipsat,$shipdef,$shipquan,$shiphp,$shipvec,$shipname,$price,$demand) = split(/<>/,$sp_ship[$_]);
			next if ($adven + $piracy + $trade) < $min_demand * $demand;
			$price = $price * 1 if $owner == $id;
			print qq|<input type=radio name=cship value="sp$_">|;
			print qq|<img src="$img/$shipimg" height=15>$shipname：$price G<br>|;
			print qq|[攻撃力：$shipsat 防御力：$shipdef <br>積載：$shipquan 耐久：$shiphp <br>速度：$shipvec]<br>\n|;
		}
	}
	&id_ps;
print <<CTDN;
<div align=right>
<input type=hidden name=mode value="ctrade_yard">
<input type=submit value="$sub_lbl" class=button></div></form><br>
<form method=$method action=$seacgi>
アイテム購入：<br>
CTDN
	&reload;
	my @citem_ind = split(/△/,$citem);
	foreach (0 .. $#citem_ind) {
		($sellitem,$price) = split(/,/,$citem_ind[$_]);
		$checked = $_ == 0 ? ' checked' : '';
		print qq|<input type=radio name=citem value="$_"$checked>|;
		print qq|$sellitem：$price G<br>\n|;
	}
	&id_ps;
print <<CTBM;
<div align=right>
<input type=hidden name=mode value="ctrade_item">
<input type=submit value="$sub_lbl" class=button></div>
CTBM
if ($csell && (!$buyer || $buyer eq $id || $owner eq $id)) {
	print qq|</form><br><form method=$method action=$seacgi>\n|;
	print qq|町買収：<br>\n|;
	&reload;
	print qq|<input type=radio name=cbuy value="1">|;
	print qq|町買収：$csell G<br>\n|;
	&id_ps;
	print qq|<div align=right>\n|;
	print qq|<input type=hidden name=mode value="ctrade_csell">\n|;
	print qq|<input type=submit value="$sub_lbl" class=button></div>\n|;
}
	&form_table('down');
}

# Sub Ctrade Trade #
sub ctrade_trade {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	require 'csys.cgi';
	&get_city;
	if ($F{'quan'} =~ /[^0-9]/) { &play("数の入力が不正です");exit }
	my @city_goods = split(/△/,$cload);
	($goods,$crest,$price) = split(/,/,$city_goods[$F{'cgoods'}]);
	if (!$goods) { &play; exit }
	my $temp_price = $price;
	if ($owner == $id) { $price = 0 }
	&trade_check;
	$action = '';
	$cadded = $crest - $F{'quan'};
	if ($cadded > 0) {
		splice(@city_goods , $F{'cgoods'} , 1 , "$goods,$cadded,$temp_price");
	}
	elsif ($cadded <= 0) {
		splice(@city_goods , $F{'cgoods'} , 1 );
		$F{'quan'} = $crest;
	}
	$cmoney += $F{'quan'} * $price;
	$cload = join('△',@city_goods);
	&set_city;
	$money -= $F{'quan'} * $price;
	@my_load = split(/△/,$load);
	foreach $ind(@my_load) {
		($load_name,$load_quan) = split(/,/,$ind);
		if ($load_name eq $goods) {
			$added = $load_quan + $F{'quan'};
			map {$_ = "$load_name,$added" if $_ eq "$load_name,$load_quan";} @my_load;
			$load = join('△',@my_load);
			&msg("$load_nameを$F{'quan'}個　追加購入しました");
			&add_record("$load_nameを ＠$priceで $F{'quan'}個 追加購入");
			$F{'cmode'} = 2;
			&play;
			exit
		}
	}
	$load = join('△',@my_load,"$goods,$F{'quan'}");
	&msg("$goodsを$F{'quan'}個　購入しました");
	&add_record("$goodsを ＠$priceで $F{'quan'}個 購入");
	$F{'cmode'} = 2;
	&play;
}

# Sub Ctrade Yard #
sub ctrade_yard {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	require 'csys.cgi';
	&get_city;
	my @city_ship = split(/△/,$cship);
	if ($F{'cship'} =~ /sp/) {
		$sp = 1;
		$F{'cship'} =~ s/sp//;
	}
	($shipimg, $shipsat,$shipdef,$shipquan,$shiphp,$shipvec,$shipname,$price) = split(/,/,$city_ship[$F{'cship'}]) if !$sp;
	if ($sp) {
		($shipimg, $shipsat,$shipdef,$shipquan,$shiphp,$shipvec,$shipname,$price,$demand) = split(/<>/,$sp_ship[$F{'cship'}]);
		&error("不正です") if ($adven + $piracy + $trade) < $min_demand * $demand;
	}
	if (!$shipimg) { &play; exit }
	if ($owner == $id) {
		$price = 0 if !$sp;
		$price = $price * 1 if $sp;
	}
	if ( $money < $price ) { &play("資金が足りません"); exit }
	&ship_data;
	if ( $#ship_ind == 16 ) { &play("これ以上船は買えません"); exit}
	if ( $#ship_ind < 16 ) {
		push(@ship_ind , "$shipimg, $shipsat,$shipdef,$shipquan,$shiphp,$shipvec,$shipname");
		&msg("$shipnameを買いました");
		&add_record("$shipnameを $priceで 購入")
	}
	$action = '';
	$money -= $price;
	if (!$sp) {
		splice(@city_ship , $F{'cship'} ,1);
		$cship = join('△' , @city_ship);
		$cmoney += $price;
		&set_city;
	}
	$F{'cmode'} = 2;
	&play;
}

# Sub Ctrade Item #
sub ctrade_item {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	require 'csys.cgi';
	&get_city;
	my @citem_ind = split(/△/,$citem);
	($sellitem,$price) = split(/,/,$citem_ind[$F{'citem'}]);
	if (!$sellitem) { &play; exit }
	if ($owner == $id) { $price = 0 }
	if ( $money < $price ) { &play("資金が足りません"); exit }
	my @item_check = split(/,/,$item_line);

	$item_line = join(',' , @item_check , $sellitem);
	$money -= $price;
	&msg("$sellitemを購入しました");
	&add_record("$sellitemを $priceで 購入");
	$cmoney += $price;
	splice(@citem_ind , $F{'citem'} , 1);
	$citem = join('△',@citem_ind);
	&set_city;
	$F{'cmode'} = 2;
	&play;
}

# Sub Ctrade Bank #
sub ctrade_bank {
	&form_table('up','100%',1);
	&get_city;
	my @citybank = split(/△/,$city_line);
	foreach (@citybank) {
		($bnum,$bquan) = split(/,/);
		if ($bnum == $port) { $find = 1; last }
	}
	$bquan = $find ? $bquan : 0;
	print qq|$cname 銀行(料金：引出×$crate％)|;
print <<CBKU;
</td></tr><tr><td align=center>
預金額：$bquan G<br><br>
預入　<input type=text name=quan class=text size=15>G
<input type=hidden name=mode value="ctrade_inbk">
CBKU
	&reload;
	&id_ps;
	&submit_button;
print <<CBKD;
</form><form method=$method action=$seacgi>
引出　<input type=text name=quan class=text size=15>G
<input type=hidden name=mode value="ctrade_outbk">
CBKD
	&reload;
	&id_ps;
	&submit_button;
	&form_table('down');
}

# Sub Ctrade In Bank #
sub ctrade_inbk {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	if ($F{'quan'} =~ /[^0-9]/) { &play("数の入力が不正です");exit }
	if ($money < $F{'quan'}) { &play("資金が足りません"); exit }
	$money -= $F{'quan'};
	my @citybank = split(/△/,$city_line);
	foreach (0 .. $#citybank) {
		($bnum,$bquan) = split(/,/,$citybank[$_]);
		if ($bnum == $port) {
			$bquan += $F{'quan'};
			splice(@citybank , $_ , 1 , "$bnum,$bquan");
			$city_line = join('△' , @citybank);
			$find = 1;
			last
		}
	}
	if (!$find) { $city_line = join('△' , @citybank , "$port,$F{'quan'}") }
	&msg("$F{'quan'} G 預けました");
	&get_port($area,$port);
	&add_record("$p_nameの銀行に$F{'quan'} G 預金");
	&play;
}

# Sub Ctrade Out Bank #
sub ctrade_outbk {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	if ($F{'quan'} =~ /[^0-9]/) { &play("数の入力が不正です");exit }
	my @citybank = split(/△/,$city_line);
	foreach (0 .. $#citybank) {
		($bnum,$bquan) = split(/,/,$citybank[$_]);
		if ($bnum == $port) {
			if ($bquan - $F{'quan'} <= 0) {
				splice(@citybank , $_ , 1);
				$F{'quan'} = $bquan
			} else {
				$bquan -= $F{'quan'};
				splice(@citybank , $_ , 1 , "$bnum,$bquan")
			}
			$city_line = join('△' , @citybank);
			$find = 1;
			last
		}
	}
	if (!$find) { &play("この銀行には預金していません"); exit }
	require 'csys.cgi';
	&get_city;
	my $fee = int($F{'quan'} * $crate * 0.01);
	$money += $F{'quan'} - $fee;
	$cmoney += $fee if $owner ne $id;
	&set_city;
	&get_port($area,$port);
	&msg("$F{'quan'} G を引出し、$fee G を手数料として支払いました");
	&add_record("$p_nameの銀行から$F{'quan'} G 引出");
	&play;
}

# Sub Ctrade City Sell #
sub ctrade_csell {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	if ($F{'cbuy'} ne '1') { &play; exit }
	require 'csys.cgi';
	&get_city;
	if ($buyer && $buyer ne $id) {
		&error("不正です") if $owner ne $id;
	}
	if ($owner == $id) { $csell = 0 }
	$pre_owner = $owner; $pre_csell = $csell;
	if ( $money < $csell ) { &play("資金が足りません"); exit }
	$money -= $csell;
	$owner = $id; $owname = $name; $csell = 0;
	&set_city;
	&get_u($pre_owner);
	if (!$dead && $pre_owner ne $id) {
		$umoney += $pre_csell;
		&add_record("$nameが$cnameを買収しました。$pre_csell Gを受け取りました。",1);
		$urecord .= "$cnameが買収されました<br>";
		&set_u;
	}
	&msg("$cnameを買収しました！");
	&add_record("$cnameを $pre_csellで 買収");
	$F{'cmode'} = 2;
	&play;
}

1;
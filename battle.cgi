# Sub Enemy List #
sub enemy {
	&get_all_users;
	&form_table('up','100%',1);
	&reload;
	print qq|アタック　　|;
	&submit_button;
	print qq|</td></tr><tr><td align=left>\n|;
	foreach (@alllines) {
		($uid,$uname,$usex,$uarea,$uport,$utactics) = (split(/<>/))[0,1,3,15,16,18];
		if ( ((($port != $uport) || !$port) && ($port || $uport || ($area != $uarea))) || $id == $uid) { next }
		$checked = !$first ? ' checked' : '';
		$surrender = $utactics == 3 ? ' 白旗' : '';
		$first =1;
		$sex_img = $usex ? $jag_img : $ren_img;
		$on_click = qq|onClick="return opWin('$listcgi?mode=uprofile&uid=$uid','win6')"|;
		print qq|<input type=radio name=uid value="$uid"$checked>\n|;
		print qq|<img src="$img/$sex_img"><a href="$listcgi?mode=uprofile&uid=$uid" $on_click target=_blank>$uname</a>$surrender<br>\n|;
	}
	if (!$sex_img) { print qq|ここには誰もいません| }
	print qq|<input type=hidden name=mode value="battle">\n|;
	&id_ps;
	&form_table('down');
	&b_lift;
}

# Sub Battle #
sub battle {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	if ($#ship_ind < 0 ) { &play("船がありません"); exit }
	if (!$F{'uid'}) { &play; exit }
	&get_u($F{'uid'});
	if ( ((($port != $uport) || !$port) && ($port || $uport || ($area != $uarea))) || $id == $uid) { &play; exit }
	&b_limit;
	$urecord  .= "$nameに襲撃されました！<br>";
	if (($utactics >= 3) ||($#uship_ind < 0) || ($utactics == 2 && rand(100) < &level($texp))) {
		$piracy += 200;
		my $lost_money = int($umoney * 0.005);
		$money += $lost_money;
		$umoney -= $lost_money;
		$upiracy -= int($upiracy / 2);
		$uadven -= int($uadven / 2);
		&add_record("$nameに襲撃され降伏し、$lost_money Gを献上しました",1);
		&set_u;
		&msg("$unameは降伏しました<br>$lost_money Gを献上してきました");
		&play;
		exit
	}
	&ship_data;
	&uship_data;
	&s_sort;
	if ($tactics == 0) { $turn = @ship_ind < 3 ? @ship_ind : 3 }
	elsif ($tactics == 1) { $turn = @ship_ind < 2 ? @ship_ind : 2 }
	else { $turn = 1 }
	$uturn = $tactics - $utactics > 0 ? 1 : 0; # 被襲撃側の方がより好戦である場合
	for (0 .. ($turn - 1)) {
		$i_atked = $list[$_];
		$u_atked = int(rand(@uship));
		if ($utactics) {
			my $uavoid = $utactics == 1 ? $ufac / 3 : $ufac / 5;
			$uavoid = $uavoid * (($uship[$u_atked][5] + ($nav * 0.01))/ 7);
			if (rand(100) < $uavoid) {
				&msg("$unameの$uship[$u_atked][6]に攻撃失敗！");
				next
			}
		}
		&b_p_d;
		$a_i_btl += $i_pow;
		if ($i_pow - int($us_pow / 5) < 0) { $usailor -= 5 * $i_pow } # 水夫で耐えた場合(被)
		else {
			$usailor -= $us_pow;
			$usailor -= 1 if $usailor > 0;
			$i_pow -= int($us_pow / 5);
			if ($uship[$u_atked][4] - $i_pow > 0) {
				$uship[$u_atked][4] -= $i_pow;
				&msg("$unameの$uship[$u_atked][6]を攻撃！$i_pow ptのダメージを与えました！")
			} else {
				if($#ship < 16 ) {
					push(@ship, $uship[$u_atked]);
					&msg("$unameから$uship[$u_atked][6]を奪取！");
					$get_s .= "$uship[$u_atked][6] "
				} else {
					&msg("$unameの$uship[$u_atked][6]を撃沈！");
					$sink_s .= "$uship[$u_atked][6] "
				}
				&u_lost;
				if ($#uship < 0) { $a_u_btl = 0; last }
			}
		}
		my $ualv = &level($uaexp);
		if (rand(200) < $ualv) { $u_pow += $ualv }
		$a_u_btl += $u_pow;
		my $plv = &level($pexp);
		if (rand(200) < $plv) { $u_pow = int($u_pow * 0.9); &msg("敵をひるませました！") }
		if (&u_attack == -1) { $a_i_btl = 0; last }
		if ($utactics == 2) { last if rand(100) < $ufac * 0.5 }
	}
	for (0 .. ($uturn -1)) {
		last if $uturn == 0 || $#uship < 0;
		$i_atked = int(rand(@ship));
		$u_atked = int(rand(@uship));
		&b_p_d;
		$a_u_btl += $u_pow;
		if (&u_attack == -1) { $a_i_btl = 0; last }
	}

	if ($a_i_btl >= $a_u_btl) {
		my $pup = 3000;
		$pup += int( ($upiracy - $piracy) * 0.5 ) if $upiracy > $piracy;
		$piracy += $pup; $pexp += $pup;
		my $aup = int( ($upiracy - $piracy) * 0.01 ) if $piracy < $upiracy;
		$adven += $aup; $aexp += $aup;
		$upiracy += 100;
		$utrade += 100;
		&item_get;
		&msg("戦闘に勝利しました！");
		my $lost_money = int($umoney * rand($robmoney) * 0.01);
		if (int(rand(100)) > ($ufac / 4) && $lost_money) {
			$get_money = $lost_money;
			$money += $lost_money;
			$umoney -= $lost_money;
			&msg("$unameから$lost_money Gを略奪しました！")
		}
	} else {
		my $upup = 2000;
		$upup += int($piracy/10) if $piracy > $upiracy;
		$upiracy += $upup; $upexp += $upup;
		$piracy = int(1.05 * $piracy);
		&msg("返り討ちにされました");
		$urecord  .= "返り討ちにしました！<br>"
	}
	$get_s = 'なし' if !$get_s; $sink_s = 'なし' if !$sink_s; $get_money = '0' if !$get_money; $rob_item = 'なし' if !$rob_item;
	$uget_s = 'なし' if !$uget_s; $usink_s = 'なし' if !$usink_s;
	if ($a_i_btl == 0 && !$uturn) {
		&add_record("$unameを襲撃！襲撃失敗！");
		&add_record("$nameが急襲！回避成功！",1)
	} else {
		&add_record("$unameを襲撃！<br>獲得[奪取：$get_s、撃沈：$sink_s、資金：$get_money G、アイテム：$rob_item]<br>被害[奪取：$uget_s、撃沈：$usink_s]");
		&add_record("$nameが急襲！<br>被害[奪取：$get_s、撃沈：$sink_s、資金：$get_money G、アイテム：$rob_item]<br>獲得[奪取：$uget_s、撃沈：$usink_s]",1)
	}
	&into_ind; &into_uind;
	&set_u;
	&play
}

# Sub Battle Pre-disposal #
sub b_p_d {
	$utotal = 0;
	for(0 .. $#uship){ $utotal += $uship[$_][3] }
	&fleet;
	#アイテム攻撃攻撃側
	$lvl = int(5.9 * log($aexp + 4792) - 50);
	@item_ind = split(/,/,$item_line);
	$itm = int(@item_ind * ($lvl / 2));
	#アイテム攻撃防御側
	$ulvl = int(5.9 * log($uaexp + 4792) - 50);
	@uitem_ind = split(/,/,$uitem_line);
	$uitm = int(@uitem_ind * ($ulvl / 2));
	#艦船攻撃力
	$btl = int($atk + $ship[$_][1]);
	$ubtl = int($uatk + $uship[$_][1]);
	# 積荷割合によって水夫配置
	$is_pow = int($sailor * $ship[$i_atked][3] / $total); 
	$us_pow = int($usailor * $uship[$u_atked][3] / $utotal);
	#回避率/防御力計算
	$sdef = $ship[$_][2];
	$fac = int($cmd + $sdef);
	$usdef = $uship[$_][2];
	$ufac = int($ucmd + $usdef);
	# 戦闘力 = 艦隊戦闘力 + 水夫/５ + アイテム攻撃力 - 敵の防御力
	$i_pow = int(rand(2 * $btl) + ($is_pow / 5) + $itm - $ufac); 
	$u_pow = int(rand(2 * $ubtl) + ($us_pow / 5) + $uitm - $fac);
}

# Sub U Attack #
sub u_attack {
	if ($u_pow - int($is_pow / 5) < 0) { $sailor -= 5 * $u_pow } # 水夫で耐えた場合(自)
	else {
		$sailor -= $is_pow;
		$sailor -= 1 if $sailor > 0;
		$u_pow -= int($is_pow / 5);
		if ($ship[$i_atked][4] - $u_pow > 0) {
			$ship[$i_atked][4] -= $u_pow;
			&msg("$ship[$i_atked][6]を攻撃されました！$u_pow ptのダメージを受けました！")
		} else {
			if($#uship < 16 ) {
				push(@uship , $ship[$i_atked]);
				&msg("$unameに$ship[$i_atked][6]を奪われました！");
				$uget_s .= "$ship[$i_atked][6] "
			} else { &msg("$ship[$i_atked][6]を撃沈されました！"); $usink_s .= "$ship[$i_atked][6] " }
			&i_lost;
			return -1 if $#ship_ind < 0
		}
	}
}

# Sub Ship Sort #
sub s_sort {
	for (0 .. $#ship_ind) {
		push(@list,$ship[$_][5])
	}
	my $i = -1;
	@list = map { $_->[0] } sort { $b->[1] <=> $a->[1] } map { $i++; [$i,$_] } @list
}

# Sub Get U Ship Data #
sub uship_data {
	undef @uship;
	foreach (0 .. $#uship_ind) {
		@{$uship[$_]} = split(/,/,$uship_ind[$_])
	}
}

# Sub Into I ind #
sub into_ind {
	undef @ship_ind;
	return if @ship < 0;
	foreach (0 .. $#ship) {
		next if !$ship[$_][0];
		push(@ship_ind , "$ship[$_][0],$ship[$_][1],$ship[$_][2],$ship[$_][3],$ship[$_][4],$ship[$_][5],$ship[$_][6]")
	}
}

# Sub Into U ind #
sub into_uind {
	undef @uship_ind;
	return if $#uship < 0;
	foreach (0 .. $#uship) {
		next if !$uship[$_][0];
		push(@uship_ind , "$uship[$_][0],$uship[$_][1],$uship[$_][2],$uship[$_][3],$uship[$_][4],$uship[$_][5],$uship[$_][6]")
	}
}

# Sub Battle Limit # $battle_line=id,time△id,time△time
sub b_limit {
	my @battled = split(/△/,$battle_line);
	my $last_b = pop(@battled);
	if ($battle_line =~ /$F{'uid'},/ ) { &play("$unameは襲撃したばかりです"); exit }
	my $now = time;
	if ( ($now - $last_b)/60 < $cont ) { &play("$cont分以内に続けて戦闘はできません"); exit }
	unshift(@battled , "$F{'uid'},$now");
	$battle_line = join('△' , @battled , $now);
}

# Sub Battle Lift #
sub b_lift {
	my @battled = split(/△/,$battle_line);
	my $last_b = pop(@battled);
	my $now = time;
	my @battled = grep { ($now - (split(/,/))[1])/(60*60*24) < $same } @battled;
	$battle_line = join('△' , @battled , $last_b);
}

# Sub I Lost #
sub i_lost {
	&fleet;
	undef @my_load;
	$rate = $total ? 1 - ($ship[$i_atked][3] / $total) : 0;
	$food = int($food * $rate);
	my @my_lt = split(/△/,$load);
	foreach (0 .. $#my_lt) {
		($load_name,$load_quan) = split(/,/,$my_lt[$_]);
		$load_quan = int($load_quan * $rate);
		push(@my_load , "$load_name,$load_quan") if $load_quan != 0;
	}
	$load = join('△' , @my_load);			
	splice(@ship , $i_atked ,1 )
}

# Sub U Lost #
sub u_lost {
	$utotal = 0;
	undef @u_load;
	for(0 .. $#uship){ $utotal += $uship[$_][3] }
	$urate = $utotal ? 1 - ($uship[$u_atked][3] / $utotal) : 0;
	$ufood = int($ufood * $urate);
	my @u_lt = split(/△/,$uload);
	foreach (0 .. $#u_lt) {
		($uload_name,$uload_quan) = split(/,/,$u_lt[$_]);
		$uload_quan = int($uload_quan * $urate);
		push(@u_load , "$uload_name,$uload_quan") if $uload_quan != 0;
	}
	$uload = join('△' , @u_load);			
	splice(@uship , $u_atked ,1 )
}

# Sub Item Get #
sub item_get {
	return if !$uitem_line;
	return if int(rand(100)) < ($ufac / 4);
	my @uitem_ind = split(/,/,$uitem_line);
	srand(time*time);
	my $rob = int(rand($#uitem_ind));
	my @item_check = split(/,/,$item_line);
	foreach (@item_check) { if ($_ eq $uitem_ind[$rob]) { $find = 1; last } }
	return if $find;
	$item_line = join(',' , @item_check , $uitem_ind[$rob]);
	&msg("$uitem_ind[$rob]を奪いました！");
	$rob_item = $uitem_ind[$rob];
	splice(@uitem_ind , $rob , 1);
	$uitem_line = join(',' , @uitem_ind)
}

1;
# Sub Bar #
sub bar_meet {
	if ($F{'ad'}) { &ad_dis; return }
	&get_all_users;
	&form_table('up','100%',1);
	&reload;
	print qq|冒険情報を聞く　　|;
	&submit_button;
	print qq|<input type=hidden name=mode value="play">\n|;
	print qq|<input type=hidden name=ad value="1">\n|;
	&id_ps;
	&form_table('down');
	print qq|<table width="100%" bgcolor=$t_bgcol border="1" bordercolor=$bdcol cellspacing=0><tr><td align=center>\n|;
	print qq|来店者</td></tr><tr><td align=center>\n|;
	foreach (@alllines) {
		($uid,$uname,$usex,$uarea,$uport,$upoint,$ufriend_line) = (split(/<>/))[0,1,3,15,16,17,22];
		if ($uport == $port && $upoint == 5 && $uid != $id) {
			if ( $friend_line !~ /$uid/ ) {
				if (!$friend_line) { $friend_line = "$uid,$uname" }
				else { $friend_line .= "△$uid,$uname" }
			}
			if ( $ufriend_line !~ /$id/ ) {
				&get_u($uid);
				if (!$ufriend_line) { $ufriend_line = "$id,$name" }
				else { $ufriend_line .= "△$id,$name" }
				&set_u;
			}
			$sex_img = $usex ? $jag_img : $ren_img;
			$on_click = qq|onClick="return opWin('$listcgi?mode=uprofile&uid=$uid','win6')"|;
			print qq|<img src="$img/$sex_img"><a href="$listcgi?mode=uprofile&uid=$uid" $on_click target=_blank>$uname</a><br>\n|;
		}
	}
	if (!$sex_img) { print qq|誰もいません| }
	print qq|</td></tr></table>\n|;


print <<bbs
<br><table width="100%" bgcolor=$t_bgcol border="1" bordercolor=$bdcol cellspacing=0><tr><td align=center>伝言板</td></tr><tr><td>
<FORM METHOD="POST" ACTION="bbs/say.cgi" TARGET="i">
<iframe src="bbs/say.cgi" width="195" height="150" name="i" frameborder="0"></iframe>
name:<br><INPUT NAME="name" TYPE="text" SIZE="8" CLASS="input" VALUE=""><br>
say:<BR><INPUT NAME="comment" TYPE="text" SIZE="35" CLASS="input"><br>
<INPUT type="submit" value="Send" >　<input type=reset value="Reset">
</FORM></td></tr></table>
bbs
}

# Sub Adventure Display #
sub ad_dis {
	my @adfline = &open_dat("$datadir/$adfiles");
	&form_table('up','100%',1);
	&reload;
	print qq|冒険情報　　|;
	&submit_button;
	print qq|</td></tr><tr><td align=left>\n|;
	foreach (0 .. $#adfline) {
		($harea,$hport,$price,$file)
		= split(/<>/,$adfline[$_]);
		if ($harea =~ /$area/ || $hport =~ /$port/) {
			$checked = !$first ? ' checked' : '';
			$first = 1;
			print qq|<input type=radio name=goods value="$_"$checked>$price G<br>|;
		}
	}
	print qq|情報がありません| if !$first;
	print qq|<input type=hidden name=mode value="adven">\n|;
	print qq|<input type=hidden name=check value="$first">\n|;
	&id_ps;
	&form_table('down');
}

# Sub Bar Trade #
sub bar_trade {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	if ($F{'quan'} =~ /[^0-9]/) { &play("数の入力が不正です");exit }
	$F{'quan'} = int($F{'quan'});
	if ( $F{'goods'} == 1 ) {
		$price = int($pay * (100 - &level($pexp))/100);
		&trade_check;
		$action = '';
		$sailor += $F{'quan'};
		$money -= $price * $F{'quan'};
		&msg("リフレクトシールドを$F{'quan'}ＲＳ　装着しました");
		&add_record("リフレクトシールドを ＠$priceで $F{'quan'}ＲＳ 装着");
		&play; return;
	} elsif ( $F{'goods'} == 3 ) {
		$price = $f_price;
		&trade_check;
		$action = '';
		$food += $F{'quan'};
		$money -= $f_price * $F{'quan'};
		&msg("シップエナジーを$F{'quan'}　購入しました");
		&add_record("シップエナジーを ＠$priceで $F{'quan'}個 購入");
		&play; reurtn;
	} elsif ( $F{'goods'} == 2 ) {
		&sell_check;
		$action = '';
		$sailor -= $F{'quan'};
		if ($sailor < 0 ) { $sailor = 0; $F{'quan'} = '全て'; }
		&msg("リフレクトシールドを$F{'quan'}　装脱しました");
		&add_record("リフレクトシールドを $F{'quan'}ＲＳ 装脱");
		&play; return;
	} elsif ( $F{'goods'} == 4 ) {
		&sell_check;
		$action = '';
		$food -= $F{'quan'};
		if ($food < 0 ) { $food = 0; $F{'quan'} = '全て'; }
		&msg("シップエナジーを$F{'quan'}　破棄しました");
		&add_record("シップエナジーを $F{'quan'}個 破棄");
		&play; return;
	}
}


# Sub Adven #
sub adven {
	get_me($F{'id'});
	if (($action ne $F{'reload'}) || !$F{'check'}) { &play; exit }
	my @adfline = &open_dat("$datadir/$adfiles");
	($harea,$hport,$price,$file,$fguide) = split(/<>/,$adfline[$F{'goods'}]);
	if ($money < $price) { &play("お金が足りません"); exit }
	$money -= $price;
	$quest_flag = $file;
	open(IN,"$datadir\/$file");
	$quest_line = <IN>;
	close(IN);
	chomp($quest_line);
	$quest_line .= ",0";
	&msg("冒険情報を買いました<br>$fguide");
	&add_record("$fguide");
	&play
}

1;
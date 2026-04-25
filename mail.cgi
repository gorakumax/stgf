# Sub Mail Form #
sub mail_form {
	&get_me($F{'id'});
	&header;
	&title;
	&table('up','95%',1);
	&label('手紙を送る');
	print qq|$unameに手紙を送りました<br><br>\n| if $uname;
	@friend = split(/△/,$friend_line);
	print qq|誰に手紙を送りますか|;
	print qq|<form method=$method action=$listcgi><input type=hidden name=mode value='mail_check'>\n|;
	print qq|<input type=hidden name=id value="$F{'id'}"><input type=hidden name=ps value="$F{'ps'}"><input type=submit value='友人チェック'></form>\n|;
	print qq|<hr class=text><form method=$method action=$listcgi>\n|;
	print qq|<input type=radio name=uid value="admin" checked>　 管理者<br>\n|;
	foreach (0 .. $#friend) {
		($mid,$mnm) = split(/,/,$friend[$_]);
		print qq|<input type=radio name=uid value="$mid">|;
		print qq|　 <a href="$listcgi?mode=uprofile&uid=$mid&return=1">$mnm</a><br>\n|;
	}
	print qq|<hr class=text>\n|;
	print qq|<textarea name=message cols=30 rows=5 class=text></textarea><br>\n|;
	print qq|資金援助：<input type=text name=quan size=10> G<br>\n|;
	my @item_ind = split(/,/,$item_line);
	if ($#item_ind >= 0) {
		print qq|<input type=checkbox name="sell" value="1">\n|;
		print qq|アイテム取引：<select name="give">|;
	}
	foreach (0 .. $#item_ind) {
		print qq|<option value="$_">$item_ind[$_]|;
	}
	print qq|</select>| if $#item_ind >= 0;
	print qq|<input type=hidden name=mode value='send_mail'>\n|;
	print qq|<input type=hidden name=id value="$F{'id'}">\n|;
	print qq|<input type=hidden name=ps value="$F{'ps'}">\n|;
	&submit_button;
	print qq|</form>\n|;
	&table('down');
	print qq|<br>\n</body></html>\n|
}

# Sub Send Mail #
sub send_mail {
	&error("手紙の長さは半角$def_ml文字まで") if length $F{'message'} > $def_ml;
	&error("内容が未入力です") if !$F{'message'};
	&error("相手が居ません") if !$F{'uid'};
	$F{'message'} =~ s/<br>//g;
	&get_me($F{'id'});
	if ($F{'uid'} eq 'admin') {
		my(@mailline) = &open_dat("$datadir\/admin\.dat");
		&get_date(time) if !$date;
		pop(@mailline) if @mailline >= 50;
		unshift(@mailline,"[$date] $name：「$F{'message'}」\n");
		&write_dat("$datadir\/admin\.dat",@mailline);
		$uname = "管理者";
		&mail_form
	} else {
		if ($F{'quan'}) {
			&error("援助金の入力が不正です") if $F{'quan'} =~ /[^0-9]/;
			$aid = int($F{'quan'});
			&error("資金が足りません") if $aid > $money;
		}
		&get_u($F{'uid'});
		if ($dead) {
			&header;
			&table('up','95%',1);
			print qq|その相手は生存していません\n|;
			&return_button("mail_form",'','button');
			&table('down');
			print qq|<br>\n</body></html>\n|;
			exit
		}
		if (($F{'quan'} || $F{'sell'}) && $host eq $uhost && $os eq $uos && $bz eq $ubz && $host) { &error("その相手には援助金・アイテムを送れません") }
		if ($F{'sell'}) {
			my @item_ind = split(/,/,$item_line);
			&error("アイテムがありません") if $#item_ind < 0;
			my @uitem_ind = split(/,/,$uitem_line);

			&add_record("$unameに $item_ind[$F{'give'}]を 献上");
			$urecord .= qq|$nameがアイテム＜$item_ind[$F{'give'}]＞を<br>献上してきました<br>|;
			&add_record("$nameから アイテム＜$item_ind[$F{'give'}]＞を 受領",1);
			$uitem_line = join(',',@uitem_ind,$item_ind[$F{'give'}]);
			splice(@item_ind , $F{'give'} , 1);
			$item_line = join(',' ,@item_ind);
			&set_me if !$aid;
		}
		if ($aid) {
			$money -= $aid;
			$umoney += $aid;
			&add_record("$unameに$aid G援助金を送りました");
			&add_record("$nameから$aid Gの援助金をもらいました",1);
			$urecord .= "援助金が来ました<br>";
			&set_me;
		}
		&add_record("$name：「$F{'message'}」",1);
		$urecord .= "手紙が来ました<br>";
		&set_u;
		&mail_form
	}
}

# Sub Mail Check #
sub mail_check {
	&get_me($F{'id'});
	@friend = split(/△/,$friend_line);
	foreach (@friend) {
		($mid,$mnm) = split(/,/);
		open(IN,"$usrdir\/$mid\.dat") || next;
		$fline = <IN>;
		close(IN);
		($fid,$fname) = split(/<>/,$fline);
		if ($mnm ne $fname) { next }
		push(@alive,$_)
	}
	$friend_line = join('△',@alive);
	&set_me;
	&mail_form;
}

# Sub Submit Button #
sub submit_button {
print <<SUBMIT;
<div align=right>
<input type=submit value="$sub_lbl" class=button>
</div>
SUBMIT
}

# Sub Add Record #
sub add_record {
	&get_date(time) if !$date;
	if ($_[1] && $_[0]) {
	    $words =  "[$date] $_[0]\n";
	    pop (@ulines) if @ulines >= $def_om;
	    unshift (@ulines,$words);
	}
	elsif ($_[0]) {
	    $words =  "[$date] $_[0]\n";
	    pop (@ilines) if @ilines >= $def_om;
	    unshift (@ilines,$words);
	}
}

# Sub Get Date #
sub get_date {
	($sec,$min,$hour,$day,$month,$year) = localtime($_[0]);
	$year += 1900;
	$month++;
	$date   = sprintf("%04d\/%02d\/%02d",$year,$month,$day);
}

1;
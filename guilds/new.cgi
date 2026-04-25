# Sub Make Guild #
sub make_g {
	&del_chek;
	&header;
	print qq|<center><H2><font color=#4169e1>$title</font></H2><br>\n|;
	print qq|<H3><strong>ギルド設立</strong></H3>\n|;
	print qq|<form method=$method action=$cgiurl><table><tr><td align=right>$label[0]：</td><td><input type=text name="g_nm" size="$nm_ln" maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>$label[1]：</td><td><input type=text name="g_kind" size="$nm_ln" maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>あなたの名前：</td><td><input type=text name="u_name" size="$nm_ln" maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>Mail（任意）：</td><td><input type=text name="m_mail" size="20"></td></tr>\n|;
	print qq|<tr><td align=right>管理パスワード：</td><td><input type=text name="ps_a" size=10 maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>ギルドパスワード：</td><td><input type=text name="ps_b" size=10 maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td colspan=2 align=center><input type=submit value="設立！" class=button></td></tr></table>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="build_g">\n|;
	print qq|</form><br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Build Guild #
sub build_g {
	&error("$label[0]がありません") if !$F{'g_nm'};
	&error("$label[0]は半角$nm_ln文字まで") if length $F{'g_nm'} > $nm_ln;
	&error("$label[1]がありません") if !$F{'g_kind'};
	&error("$label[1]は半角$nm_ln文字まで") if length $F{'g_kind'} > $nm_ln;
	&error("あなたの名前がありません") if !$F{'u_name'};
	&error("三角「△」は使用できません") if  $F{'u_name'} =~ /△/;
	&error("半角コロン「:」は使用できません") if $F{'u_name'} =~ /:/;
	&error("名前は半角$nm_ln文字まで") if length $F{'u_name'} > $nm_ln;
	&error("メールの入力が不正です") if  $F{'m_mail'} && $F{'m_mail'} !~ /(.*)\@(.*)\.(.*)/;
	&error("管理パスワードを設定してください") if !$F{'ps_a'};
	&error("ギルドパスワードを設定してください") if !$F{'ps_b'};

	&get_alldata;
	&error("総ギルド数が$limitに達したため、新規設立停止中です。") if $limit && @all_line >= $limit;
	($namecheck) = grep { $_->[0] eq $F{'g_nm'} }
	   	   	   map  { [(split(/<>/))[1]] } @all_line;
	&error("その組織名は既にあります") if $namecheck;
	($idcheck) = map  { $_->[0] }
			 sort { $b->[0] <=> $a->[0] }
			 map  { [(split(/<>/))[0]] } @all_line;
	$num = split(/<>/,$all_line[$#all_line]);
	$g_id = sprintf("%04d",$idcheck + 1);
	$g_name = $F{'g_nm'};
	$ps_a = &set_crypt($F{'ps_a'});
	$ps_b = &set_crypt($F{'ps_b'});
	$g_kind = $F{'g_kind'};
	$g_pre = $F{'u_name'};
	$g_num = 1;
	$g_mem = "$F{'u_name'},$F{'m_mail'}";
	$g_note = "設立しました！";

	&set_guild;
	chmod(0666,"$datadir\/$g_id\.dat");

	&header;
	print qq|<center><H2><font color=#4169e1>$title</font></H2><br>\n|;
	print qq|<H3>$g_nameを設立しました</H3>\n|;
	print qq|管理パスワードは「$F{'ps_a'}」、ギルドパスワードは「$F{'ps_b'}」です。<br>\n|;
	print qq|ギルドの管理には管理パスワードが必要です。（メンバー追加など）<br>\n|;
	print qq|$label[4]の変更にはギルドパスワードが必要です。<br>\n|;
	print qq|<br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Delete Check #
sub del_chek {
	opendir(DIR,"$datadir") || &error("$datadirというディレクトリが無いかパーミッションが不正です");
	my @all_files = sort grep /\.dat/,readdir(DIR);
	closedir(DIR);
	foreach (@all_files) {
		if(time > (stat("$datadir\/$_"))[9] + ($del_lim * 24 * 3600)) { unlink("$datadir\/$_") }
	}
}

1;
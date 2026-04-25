# Sub Introduce #
sub introduce {
	&get_me($F{'id'});
	&header;
	&title;
	&label('自己紹介');
	print qq|<form method=$method action=$listcgi>\n|;
	&table('up','95%',1);
print <<INTRO;
プロフィールの編集を出来ます。<br>
改行・タグは無効です。<br>
<textarea name=in cols=30 rows=4 class=text>$intro</textarea><br>
所属（ギルド）<br>
<input type=text name=guild value="$ip" size=$ltx_wth class=text><br>
メール（任意）<br>
<input type=text name=ml value="$mail" size=$ltx_wth class=text><br>
ホームページ（任意）<br>
<input type=text name=ul value="$url" size=$ltx_wth class=text>
<input type=hidden name=mode value="set_introduce">
<input type=hidden name=id value="$F{'id'}">
<input type=hidden name=ps value="$F{'ps'}">
<div align=right>
<input type=submit value="$sub_lbl" class=button>
</div>
INTRO
	&table('down');
	print qq|</form><br>\n</body>\n</html>\n|;
}

# Sub Set Introduce #
sub set_introduce {
	&get_me($F{'id'});
	&error("自己紹介文の長さは半角$def_ib文字まで") if length $F{'in'} > $def_ib;
	&error("メールの入力が不正です") if  $F{'ml'} && $F{'ml'} !~ /(.*)\@(.*)\.(.*)/;
	&error("所属名が長すぎます") if length $F{'guild'} > 16;

	&get_all_users;

	($mailcheck) = grep { $_->[0] ne $F{'id'} }
	   	   	 grep { $_->[1] && $_->[1] eq $F{'ml'} }
	   	   	 map  { [(split(/<>/))[0,4]] } @alllines if $F{'ml'};
	($urlcheck)  = grep { $_->[0] ne $F{'id'} }
	   	   	 grep { $_->[1] && $_->[1] eq $F{'ul'} }
	   	   	 map  { [(split(/<>/))[0,5]] } @alllines if $F{'ul'};

	if ($mailcheck) { &error("そのメールは既に使用されています") }
	if ($urlcheck)  { &error("そのサイトアドレスは既に使用されています") }

	$intro =  $F{'in'};
	$mail =  $F{'ml'};
	$url =  $F{'ul'};
	$intro =~ s/<br>//g;
	$ip = $F{'guild'};
	$F{'uid'} = $id;
	&set_me;
	&uprofile;
}

1;
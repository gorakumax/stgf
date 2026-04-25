#!/usr/bin/perl

# 制作者情報（消さないでネ!）
# ize-Say version1.0
# http://www.ize-design.com/visualize/
# miyase@ize-design.com
# Copylight (c) VISUALIZE

require './cgi-lib.pl';

############# 初期設定 #############
$cnt = "20";		#表示する件数
$bgcolor = "#000000";	#背景色
$text = "#ffffff";	#文字色
$hr = "#ffffff";	#水平線の色
$face = "#ffffff";	#スクロールバーの色
$track = "#000000";	#スクロールバーの背景色
$arrow = "#000000";	#スクロールバーの矢印の色
########## 設定は以上です ##########

$log = "log.dat";

print "Content-type: text/html\n\n";

%form = &read_input('euc');
$name = $form{'name'};
$comment = $form{'comment'};
&jcode'convert(*name,'sjis');
&jcode'convert(*comment,'sjis');

if ( $ENV{'REQUEST_METHOD'} eq "POST" && $name ne "" && $comment ne "" ){

# セキュティ上の考慮（あやしいものは変換、タグなんかは文字として表示させる） 
$name =~ s/\&/\&amp;/g;
$name =~ s/\</\&lt;/g;
$name =~ s/\>/\&gt;/g;

$comment =~ s/\&/\&amp;/g;
$comment =~ s/\</\&lt;/g;
$comment =~ s/\>/\&gt;/g;

# 改行制御
$comment =~ s/\r\n/\n/g; # Windows系(CR,LF)->LF
$comment =~ s/\r/\n/g;   # Mac 系(CR)->LF
$comment =~ s/\n/<BR>/g; # LF -> <BR>

# 時刻を得る
($sec,$min,$hour,$day,$mon,$year) = localtime(time);
$mon++;
# yy/mm/dd の日付形式に書式を整える
$date = sprintf("%02d/%02d %02d:%02d",$mon,$day,$hour,$min);

# 発言処理
if( $name ne "" && $comment ne "" ){
	@new = (
	"<font color=\"#ffffff\">${name}</font>> $comment <font size=1>[$date]</font> <HR SIZE=\"1\" COLOR=\"$hr\">\n"
	);
}

}	# POST確認終了

if ( !open (LF, "$log") ){
print "　　\n";
}
else{
@old = <LF>;
close(LF);
}

if ( @new > 0 ){
if ( !open (LF, ">$log") ){
print "<HR>ファイル書き込みに失敗しました<HR>\n";
}
else{
@wrt_keiji = (@new,@old); # １つのリストにする
$wrt_cnt = 0;
foreach $wrt_rec (@wrt_keiji){
print LF $wrt_rec;
$wrt_cnt++;
if( $wrt_cnt >= $cnt ){
last;
}
}
close (LF);
}
}

print <<"EOF";
<HTML>
<HEAD>
<META HTTP-EQUIV="Content-type" CONTENT="text/html; charset=Shift_JIS">
<TITLE>- + - C H A T - +</TITLE>
<STYLE type="text/css"><!--
BODY{font-family:verdana,Arial;font-size:12px;scrollbar-face-color:$face;scrollbar-highlight-color:$track;scrollbar-shadow-color:$track;scrollbar-3dlight-color:$face;scrollbar-arrow-color:$arrow;scrollbar-track-color:$track;scrollbar-darkshadow-color:$face;}
A{color:$link;text-decoration:none;}
A:hover,A:active{color:$hover;}
.input{color:$t_font;font-size:12px;background-color:$t_bgcolor;border-left:1px solid $t_line;border-right:1px solid $t_line;border-top:1px solid $t_line;border-bottom:1px solid $t_line;}
textarea{color:$t_font;font-size:12px;background-color:$t_bgcolor;border-left:1px solid $t_line;border-right:1px solid $t_line;border-top:1px solid $t_line;border-bottom:1px solid $t_line;}
TABLE,TD{font-size:12px;}
.m{margin: 5px 20px 20px;}
.m1{margin: 5px 20px 20px;}
.m2{margin: 0px 0px 5px;}
--></STYLE>
</HEAD>
<BODY BGCOLOR="$bgcolor" TEXT="$text">
<DIV ALIGN="CENTER">
<TABLE WIDTH="100%" BORDER="0" CELLPADDING="0" CELLSPACING="0">
<TR><TD ALIGN="LEFT">
<HR SIZE="1" COLOR="$hr">
@new
@old
</TD></TR></TABLE><BR>
<!-- ここから下は消してはいけません -->
-+- <A HREF="http://www.ize-design.com/visualize/" TARGET="_blank"><font color=#ffffff>VISUALIZE</font></A> -+-
</DIV></BODY>
</HTML>
EOF
__END__
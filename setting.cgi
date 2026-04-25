# セッティングファイル
$ver		= '2.2';
$title		= 'Star Traders2 GalaxyForce';	# タイトル（上部）

$adps		= '0123';	# 管理者パスワード（※変更必須）
$usrdir		= 'usrdir';	# ユーザデータディレクトリ（※変更必須）
$datadir	= 'data';	# データディレクトリ（※変更必須）
$citydir	= 'city';	# 町データディレクトリ（※変更必須）
$img		= './img';	# 画像ディレクトリ
$lockkey	= 2;		# ファイルのロック(rmdir = 1,symlink = 2,no = 0)
$method		= 'POST';	# POST or GET（POST推奨）
$cookname	= 'stgalaxy';	# クッキー名(変更推奨)
$def_cp		= 0;		# 暗号化(1=yes,0=no)
$def_ip		= 0;		# IP制限(する：1、しない：0)
$def_ei		= 'esc';	# エスケープキー(パスワードの頭にこのキーを付けるとIP制限を回避できます ※変更必須)
$def_dead	= 30;		# 未更新削除（日）

$hom_url	= 'http://www.alive-inc.net/st2gf/galaxy/index.htm';	# 戻り先のURL
$hom_tgt	= '_self';	# 戻り先のターゲット(トップ='_top',自身='_self',新規='_blank')
$hom_lbl	= 'StarTraders2 GalaxyForce';	# 戻り先のラベル
$def_ho		= 1;		# 戻り先ボタンを表示する(yes = 1,no = 0)
$sub_lbl	= 'OK';		# サブミットボタンのラベル
$bak_lbl	= '戻る';	# 戻りボタンのラベル
$bdcol		= '#ffffff';	# ボーダーカラー
$t_bgcol	= '#000000';	# テーブル内カラー

$body		= '<body bgcolor=#000000 text=#ffffff>'; #ボディタグ

# 以下スタイルシート設定
$before	= '#4169e1'; # リンク色(未)
$after	= '#4169e1'; # リンク色(既)
$over	= '#FF0000'; # リンク色(現)
$style = qq|
<STYLE TYPE="text/css">
	<!--
	A:link	{ text-decoration:none;color:$before;font-weight:bold }
	A:visited { text-decoration:none;color:$after;font-weight:bold }
	A:hover   { text-decoration:none;color:$over;font-weight:bold }
	.button	{ border:solid;border-width:1pt 2pt;border-color:#633000;background-color:#fff3e6}
	-->
	</STYLE>|;
#.text   {  } 追加可能
# スタイルシートここまで
$body .= $style;

$stx_wth	= 20;		# テキスト入力欄の幅(小)
$ltx_wth	= 35;		# テキスト入力欄の幅(大)
$txb_sze	= 10;		# テキスト入力欄の文字サイズ
$smw_wth	= 450;		# ポップアップウィンドウの幅
$smw_hgt	= 450;		# 高さ
$def_nb		= 12;		# 名前の長さ（半角）
$def_ib		= 200;		# 自己紹介の長さ（半角）
$def_om		= 25; 		# 履歴数

# 以下変更不要
$lockfile	= './sealock';	# ロックファイル名
$get_remotehost = 0;		# ホストの取得方法（0 or 1）
$seacgi	= './sea.cgi';
$listcgi	= './list.cgi';
$newcgi	= './new.cgi';
$mailcgi	= './mail.cgi';
$eventdat	= './event.dat';
$ren_img	= 'ren.gif';
$jag_img	= 'jag.gif';
$damgif	= 'dam.gif';	# ダミー船画像
$seaimg	= 'sea.gif';	# 海画像（背景）

1;
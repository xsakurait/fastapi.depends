Depends の最大の利点は、**「テスト時に中身を差し替えられる（Overrides）」**ことです。

1. 「書き忘れ」という概念が消える（自動クローズ）

DB接続で一番怖いのは「開きっぱなし」によるパンクです。

普通に呼ぶ場合: 100箇所のAPIがあれば、100箇所で「最後は必ず close() する」と念じながら書く必要があります。1箇所でも忘れたら、深夜にサーバーが落ちます。

Dependsの場合: yield を使った共通部品を1つ作るだけ。あとは全APIがそれを使い回すので、「閉じ忘れ」というミスが構造上起こらなくなります。

2. 「テスト」が本気で楽になる（差し替え自在）

これが上流工程で重視される最大の理由です。

普通に呼ぶ場合: APIの中で db = get_db() と直接書いていると、テストの時も本物のDBを動かすしかありません。

Dependsの場合: * 開発時：本物のPostgreSQLを使う Depends

テスト時：メモリ上の超速いDBを使う Depends プログラム本体（API）の中身を 1文字も書き換えずに、テスト実行時だけ外側から「中身」をシュッと差し替えられます。

3. 「誰がログインしてるか」を一行で解決できる

認証が必要なAPIを作る際、通常はヘッダーを見て、トークンを分解して、DBでユーザーを探して…という5〜10行のコードが必要です。

Dependsを使うと: def my_api(user: User = Depends(get_current_user)): これだけで、APIが動き出した時にはすでに「ログイン中の山田さん」というデータが変数に入っています。ログインしていなければ、APIのメイン処理が動く前にFastAPIが「お引き取りください」と追い返してくれます。
# テスト用の偽物DB（メモリ上で動く爆速DB） def get_test_db(): return MemoryDB() # 【ここが魔法】FastAPIに「get_db が呼ばれたら get_test_db を出せ」と命じる app.dependency_overrides[get_db] = get_test_db # この状態でテストを実行すると、APIの中身はそのままでも # 勝手にメモリDBに繋がる！
pytestがトリガー
# 2. テスト実行時に自動で呼ばれる「仕掛け（Fixture）」 @pytest.fixture def client(): # 【ここがトリガー！】 # 本物の get_db を、テスト用の get_test_db に差し替える app.dependency_overrides[get_db] = get_test_db yield TestClient(app) # この間、テストが実行される # 【後片付け】テストが終わったら差し替えを解除する app.dependency_overrides = {}
--
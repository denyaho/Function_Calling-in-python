# 設計メモ

## 要件

自然言語のプロンプトをLLMに解釈させ、適切な関数名と入力の持つJSON形式で出力させる

単純にJSON形式に出力するだけでは、小規模のLLMにおける正答率が低くなってしまう。
小規模LLMでも精度を担保するために制約デコーディング

### 機能要件
ユーザ
 - プロンプトが定義されたファイルを指定するべき(しなかった場合はデフォルトのパス)
 - 入力したプロンプトに対応する関数呼び出しようJSONを取得できる
 - 渡した関数定義ファイルに則った引数を含むJSONを取得できる
 - 関数定義ファイルのparsing
 - LLM が出す出力を要求する型に制限
 - LLMに渡した関数定義ファイルに則って出力させる

### 非機能要件
 - JSONの出力を100%正しい形式になるようにする
 - LLMが出す関数の選択と引数の抽出で90%以上の正答率
 - 全てのテストプロンプトを五分以内に処理する
 - 不正な入力、存在しないファイル、エッジケースを適切に処理する

## 制約

 - 出力のJSON形式ではprompt, name, parametersが含まれていないといけない
 - 全てのテストプロンプトは5分以内に処理される必要がある

## 入力と出力

 - 入力
 関数定義
  {
    "name" : 関数名,
    "description": 関数の説明,
    "parameters" : {
        引数: {
            "type": 引数の型,
        }
    },
    "returns" : {
        "type": returnの型
    }
  }
 プロンプト


- 出力
出力の型
{
    {
        "prompt": 入力プロンプト,
        "name": 関数の名前,
        "parameters": {"引数": 引数の具体的な数値}
    }
}

## 処理の分担
 
1. CLI/main.py: 引数解析、実行管理
2. Loaderクラス: JSON読み込み、 pydantic検証
3. FunctionCallingService: LLMに対する入力などの処理を行う
4. ConstrainedDecoding: 制限つきDecodeを行う。
5. JSONFormat: JSONフォーマットに準拠しているか確認
6. LLMクラス: LLMの処理を担当
7. OutputWriter: 結果をファイルに出力


## 処理シーケンス

[起動時に一回だけ]
1. CLI/main.py(argsを入力)
 初期化、入力処理(function_definitionなどのファイルを読み込む)
2. Loader(ファイルパスを入力として受け取る)
 Pydanticを用いてfunction_definitionの構造に問題がないかを処理
3. SDKを初期化し、vocabファイルを読み込む
4. 関数名用の FSM と、関数ごとの引数用 FSM を構築し、状態ごとの許可トークン索引を作る

[生成のループごと]
5. 関数名を制約に従って生成
6. 関数定義から、選ばれた関数名に必要な引数を取得、適切なFSMを取得
7. 引数の JSON を制約付きで生成し、受理状態に達したら終了
8. 出力形式が正しいかを検証し、エラーがあればエラー処理の実施


手順	処理	担当
1	関数定義とプロンプトを取得・検証	InputLoader
2   関数名、引数の型ごとのFSMを構築     FSMBuilder
3   許可トークン索引に従って関数名の出力を制限 ConstarinedDecoder
4   選択された関数に従って必要な引数に対するFSMを使って制限をかけ出力
5	JSONを検証し、ファイルに出力	OutputValidator / OutputWriter

##　詳細設計
クラス:FunctionCalling
 call: LLMに対し、関数定義を渡し出力を得る

クラス: Constraint
 FSM, TrieTreeに対して以下の共通の処理を実装する

 allowed_token_ids: 
 　TrieTreeに関しては、事前に関数名をencodeしてツリー構造で管理しているので、有効なトークンを取得
   FSMに関しては、tokenと文字の対応表を渡して、有効なtokenを取得
 advance:
  入力として受け取ったtokenIDを使ってFSM, TrieTreeの制限に沿うかをチェック
  is_finished:
   正常に終わったかを確認
クラス:ConstrainedDecoding(state, input, transitions, start,accept)
 generate: FSM/TrieTreeを使って、有効なtokenをgeneratedというリストに格納
 　有効なもの以外は-intfにし、その中でlogitsが最大のものを格納する。
 これを用いて、現在どこまで出力したかを管理



build_index -> BFDの形式で、現在の状態stateと次に移動できる候補をindexにまとめる

## クラス設計


## 決めたことと理由

 - JSONの構造制約と、数値・文字列などの型の制約は分離しない
2 関数定義ファイルから各関数の引数名・引数型を取得し、それぞれの出力文法（JSONGrammar）を構築する。
JSONGrammarをFSMへ変換し、State-Token Indexを生成する。これらは実行中に再利用する。
prompt、name、parametersなどの出力構造はコード側で管理する。
関数選択と引数値の生成はLLMが担当し、ConstrainedDecoderによって生成可能なトークンを制限する。
最終的なJSONは、元のプロンプト、選択された関数名、生成された引数値を組み合わせて作成する。
この設計により、構造が決定している部分の生成負荷を抑え、文法構築の重複を避ける。





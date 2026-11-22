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
7. Outputvalidator: 生成完了後、関数名・引数・型が定義に適合しているか検証する
8. Output: 検証済みの結果をJSONファイルに保存する


## 処理シーケンス

1. CLI/main.py(argsを入力)
 初期化、入力処理(function_definitionなどのファイルを読み込む)
2. Loader(ファイルパスを入力として受け取る)
 Pydanticを用いてfunction_definitionの構造に問題がないかを処理
3. FunctionCallingServiceで処理を開始
4. プロンプトを読み込む。
5. 関数ごとのJSON Grammar、Regex、FSMを構築	JSONGrammar / FSMCompiler
6. FSMとVocabularyからState-Token Indexを構築	StateTokenIndex
7. LLMで関数を選択し、該当する制約のもと引数を生成	FunctionCallingService / ConstrainedDecoder
8. OutputValidatorで出力形式が求めるものかどうかを確認
9. Outputにて出力

7. において、logitsで不必要なものを-intfにして繰り返し出力させる


手順	処理	担当
1	関数定義とプロンプトを取得・検証	InputLoader
2	関数ごとのJSON Grammar、Regex、FSMを構築	JSONGrammar / FSMCompiler
3	FSMとVocabularyからState-Token Indexを構築	StateTokenIndex
4	LLMで関数を選択し、該当する制約のもと引数を生成	FunctionCallingService / ConstrainedDecoder
5	JSONを検証し、ファイルに出力	OutputValidator / OutputWriter

##　詳細設計
クラス:FunctionCalling
 calling: LLMに対し、関数定義を渡し出力を得る
 
クラス:ConstrainedDecoding(state, input, transitions, start,accept)
 step(state, char): 1文字受け取って状態を進める
 walk(state, text): 複数文字を含むトークン全体を試す
 allowed(state, vocab): 許可できるトークンIDを集める
 generate: 候補として正しくないものを-intfにし、選んだトークンで状態を更新
 advance(state, input): 現在のstateからinputを入力して遷移可能か確認する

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


## 未決定、疑問



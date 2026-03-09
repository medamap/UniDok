# 07. C# Project Integration (.csproj / .sln)

Unity は C# スクリプトをコンパイルしてゲームを動かすためのエンジンですが、同時に Visual Studio や VS Code などの外部 IDE（統合開発環境）でコードを編集するためのプロジェクトファイル（`.csproj` や `.sln`）を自動生成する機能を持っています。

スクリプト（`.cs`）を新規作成した際に、これらのファイルがどのように変化するかを解析しました。

## 1. ファイルの変化 (.csproj)

スクリプト `Assets/UniDok/UniDokSampleBehaviour.cs` を作成した直後、プロジェクトルートにある `Assembly-CSharp.csproj` ファイルに以下の差分が発生しました。

```xml
  <ItemGroup>
    <Compile Include="Assets/TutorialInfo/Readme.cs" />
+   <Compile Include="Assets/UniDok/UniDokSampleBehaviour.cs" />
  </ItemGroup>
```

単純に、`<Compile Include="...">` タグとして新しいスクリプトの相対パスが追加されただけです。

## 2. 自動生成のルールと自動化における方針

Unity の開発において、**`.csproj` や `.sln` ファイルは「Git 等のバージョン管理に含めない（Ignoreする）」のが標準的なベストプラクティス**です。
事実、標準の Unity 用 `.gitignore` ではこれらは初めから除外対象に設定されています。（※今回のプロジェクトでも Ignore されていますが、ローカルには生成されています）

### 理由:
1. **Unity が完全に自動生成（再生成）できる**: 
   Unity エディタは `Assets/` フォルダ内の `.cs` ファイルを常に監視しており、変更や追加があれば**自動的に `.csproj` を作り直します**。
2. **環境依存の塊である**:
   `.csproj` には Unity のインストールパス（例: `C:/Program Files/Unity/...` や `/Applications/Unity/...`）などの絶対パスが大量に含まれるため、他の人と共有するとエラーになります。
3. **アセンブリ定義 (Assembly Definition)**:
   デフォルトでは全てのスクリプトは `Assembly-CSharp.csproj` に放り込まれますが、`.asmdef` ファイルを配置することで、Unity が自動的に複数の `.csproj` に分割して生成してくれます。

### 自動生成ツール（AI生成）における対応

**結論から言うと、自動化スクリプトで `.csproj` や `.sln` を生成・操作する必要は【一切ありません】。**

- AI または外部ツールは、単に `Assets/` 配下の任意のフォルダに `Hoge.cs` と `Hoge.cs.meta` （乱数GUID入り）をテキストとして書き出すだけで完了します。
- その後、プロジェクトを Unity エディタで開いた瞬間（あるいはバッチモードでビルドを回した瞬間）、Unity 自身が勝手に `.csproj` を最新の状態で（環境に合わせて）再生成し、コンパイルを通してくれます。

唯一気を付けるべきは、VS Code等で「Unity エディタを開かずに直接コードを書き始めたい」場合ですが、その場合も Unity 側で設定（Preferences > External Tools > Generate .csproj files for: Local tarball等）を済ませておけば、Unity が起動したタイミングで解決されます。完全に「Unity エンジンに任せるべき領域」です。

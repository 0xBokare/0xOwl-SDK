import ts from "../packages/javascript/node_modules/typescript/lib/typescript.js";
import { resolve } from "node:path";
const entry = resolve("packages/javascript/dist/index.d.ts");
const program = ts.createProgram([entry], {
  target: ts.ScriptTarget.ES2022,
  module: ts.ModuleKind.NodeNext,
});
const checker = program.getTypeChecker();
const source = program.getSourceFile(entry);
const rows = [];
for (let symbol of checker.getExportsOfModule(
  checker.getSymbolAtLocation(source),
)) {
  if (symbol.flags & ts.SymbolFlags.Alias)
    symbol = checker.getAliasedSymbol(symbol);
  const decl = symbol.declarations[0];
  const name = symbol.name;
  if (ts.isClassDeclaration(decl)) {
    rows.push([
      name,
      name,
      decl.heritageClauses?.[0]?.getText() || "class",
      "class",
    ]);
    for (const m of decl.members) {
      if (
        !m.name ||
        ts.isPrivateIdentifier(m.name) ||
        m.modifiers?.some((x) => x.kind === ts.SyntaxKind.PrivateKeyword)
      )
        continue;
      rows.push([
        name,
        m.name.getText(),
        m.getText(),
        m.parameters?.map((p) => p.name.getText()) ?? null,
      ]);
    }
  } else if (ts.isFunctionDeclaration(decl))
    rows.push([
      "SDK",
      name,
      decl.getText(),
      decl.parameters.map((p) => p.name.getText()),
    ]);
  else
    rows.push([
      "Types",
      name,
      name === "MethodMap"
        ? "Keyed request and response types in dist/generated.d.ts"
        : decl.getText(),
      "type",
    ]);
}
console.log(JSON.stringify(rows));

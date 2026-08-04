const imports = {
    env: {
        print(value) {
            // print("wasm print:", value | 0);
        }
    }
};

const path = scriptArgs[0];
const bytes = os.file.readFile(path, "binary");
const module = new WebAssembly.Module(bytes);
const instance = new WebAssembly.Instance(module, imports);
const runs = 50

for (let i = 0; i < runs; ++i) {
    instance.exports.main();
}

# 内置 fat jar（nexusops-autotest-loop-cli 2.0.0）

源仓构建后拷贝（源仓 = nexusops-jacoco-cli，CLI 前身命令名 nexusops-jacoco）：

```bash
./mvnw -q package -DskipTests -f ~/Code/nexusops-jacoco-cli/pom.xml
cp ~/Code/nexusops-jacoco-cli/target/nexusops-autotest-loop-cli.jar \
  plugins/autotest/lib/nexusops-autotest-loop-cli.jar
```

版本与 `nexusops-jacoco-cli` 仓发布对齐（当前 2.0.0）；升级时重新构建拷入。入口：`plugins/autotest/bin/nexusops-autotest-loop-cli`。

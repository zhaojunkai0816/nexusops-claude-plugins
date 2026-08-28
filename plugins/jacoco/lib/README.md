# 更新内置 fat jar

源仓构建后拷贝：

```bash
./mvnw -q package -DskipTests -f ~/Code/nexusops-jacoco-cli/pom.xml
cp ~/Code/nexusops-jacoco-cli/target/nexusops-jacoco.jar \
  plugins/jacoco/lib/nexusops-jacoco.jar
```

版本与 `nexusops-jacoco-cli` 发布对齐；入口：`plugins/jacoco/bin/nexusops-jacoco`。

# 内置 fat jar（nexusops-autotest-loop-cli 2.4.0）

源仓构建后拷贝（源仓 = nexusops-autotest-loop-cli，本地目录同名；CLI 前身命令名 nexusops-jacoco）：

```bash
./mvnw -q package -DskipTests -f ~/Code/nexusops-autotest-loop-cli/pom.xml
cp ~/Code/nexusops-autotest-loop-cli/target/nexusops-autotest-loop-cli.jar \
  plugins/autotest/lib/nexusops-autotest-loop-cli.jar
```

版本与 `nexusops-autotest-loop-cli` 仓发布对齐（当前 2.4.0：双源输入 / 项目维度 / 覆盖率驾驶舱看板 `report serve` / 默认排除实体类）；升级时重新构建拷入，并同步更新插件描述里的版本号。入口：`plugins/autotest/bin/nexusops-autotest-loop-cli`。

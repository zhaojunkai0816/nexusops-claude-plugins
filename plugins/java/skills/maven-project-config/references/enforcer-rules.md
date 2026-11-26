# enforcer 规则选型

> 条件加载：选 enforcer 规则集时读。落位判定树见 SKILL.md 第三节。

## 必备两条

| 规则 | 作用 | 取值 |
| --- | --- | --- |
| requireMavenVersion | 构建 Maven 版本不在区间即失败 | 与 wrapper 锁的版本一致，写区间（如 `[3.9,3.10)`）而非单点 |
| requireJavaVersion | JDK 版本不满足即失败 | 与 compiler 插件 `release` 同值（如 `[25,26)`），避免编译目标与运行时漂移 |

两条放在 parent pom 的 `build/pluginManagement` 与 `build/plugins`（pluginManagement 只声明不执行）。版本区间写死单点版本（`requireMavenVersion` 只写 `3.9.9`）会把补丁升级也拦死，用区间。

## 可选三条（按仓情取舍）

| 规则 | 抓什么 | 误报代价 | 建议 |
| --- | --- | --- | --- |
| banDuplicatePomDependencyVersions | 同一 pom 内同 GA 重复声明版本 | 几乎为零 | dM 收敛完成后开启 |
| requireUpperBoundDeps | 传递依赖版本必须 ≥ 直接依赖上界 | 与「dM 仲裁使用较低版本」策略冲突时误报 | 仅当团队策略是「不降级」时启用 |
| dependencyConvergence | 全图同 GA 必须收敛到唯一版本 | 高：传递依赖里同名不同版本极常见，强拦会挡住正常升级 | 默认不开，收敛专项用 `dependency:tree` 人工判读 |

dependencyConvergence 与 dependencyManagement 的仲裁哲学冲突：dM 选谁就是谁，规则却要求全图唯一。启用前先确认团队愿意为它清理全部传递冲突。

## 模板（放团队父 pom，占位按仓替换）

```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-enforcer-plugin</artifactId>
  <version>${maven-enforcer-plugin.version}</version>
  <executions>
    <execution>
      <id>enforce-versions</id>
      <goals><goal>enforce</goal></goals>
      <configuration>
        <rules>
          <requireMavenVersion>
            <version>[3.9,3.10)</version>
          </requireMavenVersion>
          <requireJavaVersion>
            <version>[25,26)</version>
          </requireJavaVersion>
        </rules>
      </configuration>
    </execution>
  </executions>
</plugin>
```

- 与 wrapper 保持同一事实：wrapper 的 distributionUrl 版本必须落在 enforcer 区间内，两处一起改。
- 验证：`./mvnw -q validate` 触发 enforcer；用不同 JDK 干跑一次确认能拦（`JAVA_HOME=<低版本> ./mvnw -q validate` 应失败）。

# 存量构建链切 wrapper

> 条件加载：存量 CI / 构建脚本从裸 `mvn` 切 `./mvnw` 时读。

## 为什么要一起切

裸 `mvn` 用本机装了哪个版本就是哪个；wrapper 锁的是项目声明版本。只加 wrapper 不切调用点，等于没有任何锁定。切换面一般三处：CI 流水线脚本、仓内构建 / 部署脚本、Dockerfile。

## 切换判据与动作

1. **找调用点**：grep 构建脚本与 CI 配置里所有 `mvn ` 裸调用（注意 `command -v mvn` 存在性检查要同步改成检查 `./mvnw` 可执行）。
2. **替换**：`mvn` → `./mvnw`（Windows cmd 用 `mvnw.cmd`）；脚本内路径按脚本所在目录自定位，不假设调用方 CWD。
3. **Jenkins / CI agent**：agent 需能执行 `mvnw`（Unix 权限位 `git update-index --chmod=+x mvnw`）；首次构建要能下载 distributionUrl（内网 agent 配镜像或预热 `~/.m2/wrapper`）。
4. **Dockerfile**：构建阶段 `COPY mvnw mvnw`、`COPY .mvn .mvn`、`COPY pom.xml .` 后 `./mvnw dependency:go-offline`，再拷源码——分层缓存不受 wrapper 文件变更影响。
5. **幂等验证**：真实跑一次完整构建脚本；再在干净目录克隆跑一次，确认零本机前置。

## 项目根判定变化

Maven 以 `.mvn` 所在目录为项目根（`${maven.multiModuleProjectDirectory}`）。父 pom 若用该属性定位配置文件（checkstyle configLocation 等），wrapper 落点必须在仓根；落错层级（如放进分组子目录）会让所有模块解析到错误路径——加 wrapper 后全量构建一次不能省。

## 存量仓常见坑

- `.gitattributes` 缺失导致 Windows 端 `mvnw` CRLF 无法执行。
- 构建脚本用 `mvn -f <子模块>/pom.xml`：切 `./mvnw` 后保持 `-f` 参数不变，只换命令名。
- CI 缓存目录写死 `~/.m2/repository`：wrapper 只缓存发行包于 `~/.m2/wrapper`，两者都要缓存，否则每次构建重下。

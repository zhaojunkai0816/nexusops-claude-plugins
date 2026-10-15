# 前端部署全文模板（React Dockerfile ×2 + nginx.conf + .dockerignore）

> 触发条件：项目没有等价资产时按本模板自建。镜像与版本 tag 见 [`../docker-images.md`](../docker-images.md)。
> 部署规范与红线见 [`deploy.md`](deploy.md)，本文件只给可抄全文，不复述规范。

## 〇、React 多阶段 Dockerfile（镜像内构建，任何机器可 build）

```dockerfile
# ============================= 第一阶段:pnpm 编译 React =============================
FROM swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/node:20-alpine3.20 AS builder
WORKDIR /app
# 先只拷清单装依赖——源码改动不击穿 install 层缓存
COPY package.json pnpm-lock.yaml ./
RUN npm config set registry https://registry.npmmirror.com \
    && npm install -g pnpm@9 \
    && pnpm install --frozen-lockfile
COPY . .
RUN pnpm run build

# ============================= 第二阶段:nginx 托管静态资源 =============================
FROM swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/nginx:stable-alpine3.23
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=builder /app/dist /usr/share/nginx/html/myapp   # 子路径部署:与前端构建 base 路径匹配
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
CMD ["nginx", "-g", "daemon off;"]   # 前台跑,daemon off 必须
```

## 一、React 宿主构建变体（dist 在宿主产出，镜像只 COPY）

```dockerfile
# dist 由部署脚本在宿主 pnpm build 产出(缺产物直接报错,不在镜像内 build)。
# NGINX_IMAGE 由部署脚本按宿主架构注入(arm64 → *-linuxarm64 变体 tag;amd64 → 默认 tag)
ARG NGINX_IMAGE=swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/nginx:stable-alpine3.23
FROM ${NGINX_IMAGE}
COPY nginx.conf /etc/nginx/nginx.conf
COPY dist /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
CMD ["nginx", "-g", "daemon off;"]
```

## 二、nginx.conf 全文模板（SPA + /api 剥前缀反代）

```nginx
user root;                    # 容器内托管静态资源,root 简化卷权限(不承载写场景)
worker_processes 1;
events { worker_connections 1024; }
http {
    underscores_in_headers on;          # 网关注入的下划线可信头默认会被丢,必须显式开
    client_max_body_size 20m;           # 与后端上传上限对齐并留余量(nginx 默认 1m,上传直接 413)
    sendfile on;
    keepalive_timeout 65;
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    server {
        listen 80 default_server;
        server_name _;
        root /usr/share/nginx/html;
        index index.html;

        # Docker 内嵌 DNS;proxy_pass 用变量延迟解析 upstream——后端容器没起时 nginx 也能启动
        # (写死 upstream 名,启动时解析失败直接退出)
        resolver 127.0.0.11 ipv6=off valid=30s;

        # 业务 API:变量 upstream + 显式 rewrite 剥 /api 前缀。
        # 坑:proxy_pass 用变量时 nginx 不自动剥 location 前缀,必须 rewrite;
        # 若不用变量(写死 upstream)则改用「proxy_pass http://svc:8080/;」尾 / 剥前缀,二选一勿混用
        location /api/ {
            set $backend "my-service:8080";
            rewrite ^/api/(.*)$ /$1 break;
            proxy_pass http://$backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_http_version 1.1;
            proxy_read_timeout 300s;     # 长轮询/报告类接口防过早断开
            proxy_send_timeout 300s;
        }

        # SPA:未命中静态文件回 index.html(React Router);漏了刷新非根路由 404
        location / {
            try_files $uri $uri/ /index.html;
        }
    }
}
```

反代宿主服务（不经 Docker 网络）时：`set $backend "host.docker.internal:8080"`，且 **Linux 上 docker run 必须加 `--add-host=host.docker.internal:host-gateway`**（macOS Docker Desktop 原生解析，Linux 默认不解析——远程部署机必查）。

## 三、.dockerignore 模板（前端）

```gitignore
# 多阶段:dist 由 builder 产出,不进上下文;宿主构建变体须删掉 dist/ 这行保留产物
node_modules
src
tests
test-results
coverage
.claude
```

## 四、自建后验证

- [ ] 模板按项目改完后实际 `docker build` 一次验证可构建（宿主构建变体确认 `dist/` 在上下文产物里），再交付。

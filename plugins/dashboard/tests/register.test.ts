import { describe, expect, test } from 'claude-code/testing'
import { binOf, commandSpec, openDashboard, portOf } from '../hooks/register'
import type { DashboardEngine } from '../hooks/register'

const START = { surface: 'terminal' as const, isInteractive: true, cwd: '/work/app' }

/**
 * 构造最小引擎桩（只覆盖 openDashboard 用到的两个方法）。
 *
 * @param run process.run 的行为
 * @param spawn process.spawn 的行为
 * @returns Engine 桩
 */
function engineStub(
  run: (argv: readonly string[]) => Promise<{ exitCode: number; stdout: string; stderr: string }>,
  spawn: () => AsyncIterable<unknown> = () => {
    throw new Error('spawn unavailable')
  },
): DashboardEngine {
  return {
    process: { run, spawn },
    clock: { sleep: async () => {} },
  } as unknown as DashboardEngine
}

describe('配置解析', () => {
  test('binOf：缺省命令名；字符串覆盖；空白回落', () => {
    expect(binOf(undefined)).toBe('nexusops-dashboard')
    expect(binOf({ DASHBOARD_BIN: '/opt/bin/dash' })).toBe('/opt/bin/dash')
    expect(binOf({ DASHBOARD_BIN: '   ' })).toBe('nexusops-dashboard')
  })

  test('portOf：缺省 7319；数字/字符串覆盖；非法回落', () => {
    expect(portOf(undefined)).toBe(7319)
    expect(portOf({ DASHBOARD_PORT: 8080 })).toBe(8080)
    expect(portOf({ DASHBOARD_PORT: '8081' })).toBe(8081)
    expect(portOf({ DASHBOARD_PORT: 0 })).toBe(7319)
    expect(portOf({ DASHBOARD_PORT: 'abc' })).toBe(7319)
  })
})

describe('/dashboard 命令', () => {
  test('session.start 注册 dashboard 命令', async ($, on) => {
    const names: string[] = []
    on('command.register', (_$, e) => {
      names.push(e.name)
      return { value: { command: e.name } }
    })
    on('session.start', (_$, e) => ({ cwd: e.cwd }))
    await $.session.start(START)
    expect(names).toContain('dashboard')
    expect(commandSpec().name).toBe('dashboard')
  })

  test('驾驶舱已在运行时直接打开并回报地址', async () => {
    const $ = engineStub(async (argv) => ({
      exitCode: argv[1] === 'open' ? 0 : 1,
      stdout: '',
      stderr: '',
    }))
    await expect(openDashboard($, 'nexusops-dashboard', 7319)).resolves.toContain(
      'http://127.0.0.1:7319',
    )
  })

  test('命令缺失时给出安装指引', async () => {
    const $ = engineStub(async () => {
      throw new Error('ENOENT')
    })
    await expect(openDashboard($, 'nexusops-dashboard', 7319)).resolves.toContain('npm link')
  })

  test('未运行且启动失败时给出排查方向', async () => {
    const $ = engineStub(async () => ({ exitCode: 3, stdout: '', stderr: '' }))
    await expect(openDashboard($, 'nexusops-dashboard', 7319)).resolves.toContain('启动失败')
  })

  test('启动成功后轮询到运行状态即回报地址', async () => {
    let openCalls = 0
    const $ = engineStub(
      async (argv) => {
        if (argv[1] === 'open') {
          openCalls += 1
          return { exitCode: 3, stdout: '', stderr: '' }
        }
        return { exitCode: 0, stdout: '', stderr: '' }
      },
      async function* () {
        return { code: 0, signal: null }
      },
    )
    await expect(openDashboard($, 'nexusops-dashboard', 7321)).resolves.toContain(
      'http://127.0.0.1:7321',
    )
    expect(openCalls).toBe(1)
  })
})
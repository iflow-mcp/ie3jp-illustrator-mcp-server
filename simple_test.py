#!/usr/bin/env python3
"""简单的MCP服务器测试脚本"""
import asyncio
import json
import subprocess
import sys

async def test_mcp_server():
    """测试MCP服务器"""
    # 启动服务器
    proc = await asyncio.create_subprocess_exec(
        "node", "/app/auto-mcp-upload/data/26045/dist/index.js",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    try:
        # 等待服务器启动
        await asyncio.sleep(2)
        
        # 发送初始化请求
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "clientInfo": {"name": "test-client", "version": "1.0.0"}
            }
        }
        
        proc.stdin.write(json.dumps(init_request).encode() + b"\n")
        await proc.stdin.drain()
        
        # 读取初始化响应
        response_line = await asyncio.wait_for(proc.stdout.readline(), timeout=10)
        response = json.loads(response_line.decode().strip())
        
        if "error" in response:
            print(f"初始化失败: {response['error']}")
            return False
        
        print("✅ 初始化成功")
        
        # 发送tools/list请求
        list_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }
        
        proc.stdin.write(json.dumps(list_request).encode() + b"\n")
        await proc.stdin.drain()
        
        # 读取响应（可能包含多行）
        full_response = ""
        timeout_count = 0
        max_attempts = 100
        
        for _ in range(max_attempts):
            try:
                line = await asyncio.wait_for(proc.stdout.readline(), timeout=5)
                if not line:
                    break
                    
                line_str = line.decode().strip()
                if not line_str:
                    continue
                    
                if line_str.startswith('{'):
                    full_response = line_str
                    break
            except asyncio.TimeoutError:
                timeout_count += 1
                if timeout_count > 3:
                    break
        
        if not full_response:
            print("❌ 未收到tools/list响应")
            return False
        
        response = json.loads(full_response)
        
        if "error" in response:
            print(f"❌ tools/list失败: {response['error']}")
            return False
        
        if "result" in response and "tools" in response["result"]:
            tools = response["result"]["tools"]
            print(f"✅ 成功获取到 {len(tools)} 个工具")
            
            # 显示前5个工具
            for i, tool in enumerate(tools[:5], 1):
                print(f"   {i}. {tool.get('name', 'unknown')}")
            
            if len(tools) > 5:
                print(f"   ... 还有 {len(tools) - 5} 个工具")
            
            return True
        else:
            print("❌ 响应格式不正确")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    finally:
        # 清理
        try:
            proc.terminate()
            await asyncio.wait_for(proc.wait(), timeout=5)
        except:
            proc.kill()
            await proc.wait()

if __name__ == "__main__":
    success = asyncio.run(test_mcp_server())
    sys.exit(0 if success else 1)

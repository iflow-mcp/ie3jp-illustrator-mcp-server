#!/usr/bin/env python3
"""使用subprocess测试MCP服务器"""
import json
import subprocess
import sys
import time

def test_mcp_server():
    """测试MCP服务器"""
    # 启动服务器
    proc = subprocess.Popen(
        ["node", "/app/auto-mcp-upload/data/26045/dist/index.js"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    try:
        # 等待服务器启动
        time.sleep(2)
        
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
        
        proc.stdin.write(json.dumps(init_request) + "\n")
        proc.stdin.flush()
        
        # 读取初始化响应
        response_line = proc.stdout.readline().strip()
        response = json.loads(response_line)
        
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
        
        proc.stdin.write(json.dumps(list_request) + "\n")
        proc.stdin.flush()
        
        # 读取响应 - 使用逐字节读取来处理大数据
        buffer = ""
        chunk_size = 4096
        
        while True:
            char = proc.stdout.read(1)
            if not char:
                break
                
            buffer += char
            
            # 尝试解析JSON
            try:
                if buffer.startswith('{'):
                    response = json.loads(buffer)
                    break
            except json.JSONDecodeError:
                continue
            
            # 防止缓冲区过大
            if len(buffer) > 10000000:  # 10MB限制
                print("❌ 响应数据过大")
                return False
        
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
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 清理
        proc.terminate()
        proc.wait(timeout=5)

if __name__ == "__main__":
    success = test_mcp_server()
    sys.exit(0 if success else 1)

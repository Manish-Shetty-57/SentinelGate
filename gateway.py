import httpx
from fastapi import FastAPI,Response, Request
import redis.asyncio as redis
import time

LUA_SCRIPT="""
    local bucket= redis.call("HMGET",KEYS[1],"tokens","last_refil")
    local tokens= tonumber(bucket[1])
    local last_refil= tonumber(bucket[2])

    local capacity= tonumber(ARGV[1])
    local refil_rate= tonumber(ARGV[2])
    local now= tonumber(ARGV[3])
    
    if tokens==nil then
        tokens=capacity
        last_refil=now
    else
        local elapsed= math.max(0, now-last_refil)
        tokens= math.min(capacity, tokens+elapsed*refil_rate)
        last_refil=now
    end

    local allowed=0
    if tokens >=1 then
        tokens=tokens-1
        allowed=1
    end

    redis.call("HMSET", KEYS[1], "tokens", tokens, "last_refil", last_refil)
    redis.call("EXPIRE", KEYS[1], 60)

    return allowed    
    """

app=FastAPI()
r=redis.Redis(host="localhost", port=6379, decode_responses=True)
rate_limit_script=r.register_script(LUA_SCRIPT)

@app.get("/proxy/{path:path}")
async def forward_request(path:str, request:Request):
    client_ip=request.client.host
    key=f"rate_limit:{client_ip}"

    
    
    allowed=await rate_limit_script(keys=[key],args=[5, 0.5, time.time()])
    if allowed==0:
        return Response(
            content="Too Many Requests",
            status_code=429
        )
    async with httpx.AsyncClient() as client:
        upstream_responce=await client.get(f"http://127.0.0.1:9000/{path}")

    return Response(
        content=upstream_responce.content,
        status_code=upstream_responce.status_code,
        media_type=upstream_responce.headers.get("content-type")
    )
import httpx
from fastapi import FastAPI,Response, Request
import redis.asyncio as redis

LUA_SCRIPT="""
    local count=redis.call("INCR",KEYS[1])
    if count==1 then
        redis.call("EXPIRE",KEYS[1],ARGV[1])
    end
    return count
    """

app=FastAPI()
r=redis.Redis(host="localhost", port=6379, decode_responses=True)
rate_limit_script=r.register_script(LUA_SCRIPT)

@app.get("/proxy/{path:path}")
async def forward_request(path:str, request:Request):
    client_ip=request.client.host
    key=f"rate_limit:{client_ip}"

    
    count=await rate_limit_script(keys=[key], args=[60])
    
    if count>5 :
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
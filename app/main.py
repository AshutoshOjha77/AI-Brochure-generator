from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from app.schemas import BrochureRequest, BrochureResponse
from app.service import create_brochure, create_brochure_stream

app = FastAPI(title="AI Company Brochure Generator")

@app.post("/brochure",response_model=BrochureResponse)
async def generate_brochure_endpoint(request: BrochureRequest):
    try: 
        brochure = await create_brochure(request.company_name, str(request.url))
        return BrochureResponse(
            company_name=request.company_name,
            url= str(request.url),
            brochure_markdown=brochure
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

@app.post("/brochure/stream", response_model=BrochureResponse)
async def stream_brochure_endpoint(request: BrochureRequest):
    
    return StreamingResponse(
        create_brochure_stream(request.company_name, str(request.url)),
        media_type="text/plain",)

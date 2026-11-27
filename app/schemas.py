from pydantic import BaseModel, HttpUrl

class BrochureRequest(BaseModel):
    company_name: str
    url: HttpUrl

class BrochureResponse(BaseModel):
    company_name: str
    url: str
    brochure_markdown: str
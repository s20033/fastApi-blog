import json
from os import path

from fastapi import FastAPI, Request, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

#creating fast api app
app = FastAPI()
templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")

posts= json.load(open("posts.json"))

@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
def home(request: Request):
    return templates.TemplateResponse("home.html", {"request": request, "posts": posts})

# Route for single post.
@app.get("/posts/{post_id}", include_in_schema=False)
def post_page(request:Request, post_id:int):
    for post in posts:
        if post.get("id") == post_id:
            title=post["title"][:50]
            return templates.TemplateResponse('post.html',{"request":request, "post":post, "post_id":post_id, "title":title})
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
 
    


# TO DO IN FUTURE
@app.get("/contact", include_in_schema=False)
def contact(request: Request):
    return templates.TemplateResponse("contact.html", {"request": request, "path": "/contact"})

@app.get("/about", include_in_schema=False)
def about(request: Request):
    return templates.TemplateResponse("about.html", {"request": request, "path": "/about"})

@app.get("/blogs", include_in_schema=False)
def blogs(request: Request):
    return templates.TemplateResponse("404.html", {"request": request, "posts": posts})



## Need Validation 

## Required to implement the error Handling properly. 
@app.exception_handler(StarletteHTTPException)
def general_http_exception_handler(request:Request, exception: StarletteHTTPException):
    message= (
        exception.detail
        if exception.detail
        else "An Error Occurred. Please Check your Request and Try Again!"
    )

    if request.url.path.startswith("api/"):
        return JSONResponse(
            status_code=exception.status_code,
            content={"detail":message}
        )
    
    return templates.TemplateResponse(
        request, "404.html",
        {
            "status_code":exception.status_code,
            "title":exception.status_code,
            "message": message,
        },
        status_code=exception.status_code,
    )

# Request validation error handler
@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception:RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail":exception.errors()},
        )
    
    return templates.TemplateResponse(
        request,
        "404.html",
        {
            "status_code":status.HTTP_422_UNPROCESSABLE_ENTITY,
            "title":status.HTTP_422_UNPROCESSABLE_ENTITY,
            "message":"Invalid request. Please check your input and try again.",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
    )
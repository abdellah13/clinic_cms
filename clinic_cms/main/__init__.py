from flask import Blueprint

main = Blueprint('main', __name__)

from clinic_cms.main import routes


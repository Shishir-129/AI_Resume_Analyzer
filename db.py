from sqlalchemy import create_engine # sqlalchemy is an orm, create_engine is used to connect our app with the database
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://2Q1WptbQS8m8qyp.root:ClKpEIX9pN61rfgj@gateway01.ap-southeast-1.prod.alicloud.tidbcloud.com:4000/test?ssl_ca=<CA_PATH>&ssl_verify_cert=true&ssl_verify_identity=true"

engine = create_engine(DATABASE_URL, # connecting our app to database
                    pool_pre_ping=True,  # checking connection
                    connect_args={      # adding security
                        "ssl":{
                            "ssl":True
                        }
                    }
)

SessionLocal = sessionmaker(bind=engine) # Creates a session(connection to the database for operations)
Base = declarative_base()  # creates a parent class for defining tables; every table we create must inherit from Base
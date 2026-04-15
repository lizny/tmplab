#!/usr/bin/env python3

from pytm import (
    TM,
    Actor,
    Boundary,
    Classification,
    Data,
    Dataflow,
    Datastore,
    Lambda,
    Server,
    DatastoreType,
    Assumption,
)

tm = TM("Example 2")
tm.description = """This is a reproduction of the L9K example 2 for comparison purposes"""
tm.isOrdered = True
tm.mergeResponses = True
tm.assumptions = [
    "Assume required controls exist",
]

onprem = Boundary("FRS premises")

ex2 = Boundary("Example System 2")
ex2.levels = [2]

vpc = Boundary("AWS VPC")

user = Actor("Employee")
user.inBoundary = onprem
user.levels = [2]

inputS3 = Datastore("User upload bucket")
inputS3.sourceFiles = ["pytm/pytm.py"]
inputS3.controls.isHardened = True
inputS3.inBoundary = vpc
inputS3.type = DatastoreType.AWS_S3 
inputS3.inScope = True
inputS3.storesPII = False
inputS3.maxClassification = Classification.RESTRICTED

my_lambda = Lambda("Pickup Lambda")
my_lambda.controls.hasAccessControl = True
my_lambda.inBoundary = vpc
my_lambda.levels = [1, 2]
my_lambda.usesEnvironmentVariables = True
my_lambda.controls.sanitizesInput = False
my_lambda.controls.checksInputBounds = False
business_file = Data(
    "stuff the business does", classification=Classification.RESTRICTED
)

AppEC2 = Server("EC2 Instance")
AppEC2.OS = "Linux"
AppEC2.isHardened = False
AppEC2.controls.authorizesSource = False
AppEC2.sourceCode = "gitlab/appcode.java"
AppEC2.onAWS = True
AppEC2.usesXMLParser = True
AppEC2.inBoundary = vpc

user_to_inputS3 = Dataflow(user, inputS3, "User uploads input file to the S3 bucket")
user_to_inputS3.protocol = "HTTPS"
user_to_inputS3.dstPort = 443
user_to_inputS3.data = business_file
user_to_inputS3.note = "S3 bucket sends notification to Lambda when new file is created."

inputS3_to_my_lambda = Dataflow(inputS3, my_lambda, "Lambda picks up file from S3")
inputS3_to_my_lambda.protocol = "HTTPS"
inputS3_to_my_lambda.dstPort = 443
inputS3_to_my_lambda.note = "Lambda picks up file from S3 and executes business application java code."

my_lambda_to_AppEC2 = Dataflow(my_lambda, AppEC2, "lambda runs java code on EC2 instance")
my_lambda_to_AppEC2.protocol = "HTTPS"
my_lambda_to_AppEC2.dstPort = 443
my_lambda_to_AppEC2.note = "Lambda picks up file from S3 and executes business application java code."

if __name__ == "__main__":
    tm.process()



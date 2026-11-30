from cli.cli import dispatcher, parser
import transport
from transport.CanTP import CanTransporter
from uds.Uds import Uds


def main() -> None:
    transport  = CanTransporter()
    uds = Uds(transport,2.0)
    print("Hello from demo-uds-tools!")
    while True:
        try :
            print("cli>",end="")
            cmdString = input()
            cmd =parser(cmdString)
            handler =dispatcher(cmd)
            res =handler(uds,cmd.arg)
            print("cli>",res)
            
        except  Exception as e:
            print ("error :",e)
                

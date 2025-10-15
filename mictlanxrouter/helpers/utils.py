import os
from option import Some, NONE,Result,Ok,Err
import time as T
from mictlanx.v4.summoner.summoner import SummonContainerPayload,MountX,ExposedPort
from typing import Dict,List
import humanfriendly as HF
import json as J
from mictlanx.logger.log import Log
# MICTLANX_ROUTER_LOG_NAME                 = os.environ.get("MICTLANX_ROUTER_LOG_NAME","mictlanx-router-0")
MICTLANX_ROUTER_LOG_INTERVAL             = int(os.environ.get("MICTLANX_ROUTER_LOG_INTERVAL","24"))
MICTLANX_ROUTER_LOG_WHEN                 = os.environ.get("MICTLANX_ROUTER_LOG_WHEN","h")
MICTLANX_ROUTER_LOG_SHOW                 = bool(int(os.environ.get("MICTLANX_ROUTER_LOG_SHOW","1")))
LOG_PATH                    = os.environ.get("LOG_PATH","/log")
log                         = Log(
        name                   = __name__,
        console_handler_filter = lambda x: MICTLANX_ROUTER_LOG_SHOW,
        interval               = MICTLANX_ROUTER_LOG_INTERVAL,
        when                   = MICTLANX_ROUTER_LOG_WHEN,
        path                   = LOG_PATH
)

class Utils:
    
    @staticmethod
    def dict_to_string(d):
        # Convert each key-value pair to a "key=value" string and join them with spaces
        return ' '.join(f"{key}={value}" for key, value in d.items())
    @staticmethod
    def is_true_from_str(x:str):
        if x is not None:
            return x.lower() in ["true", "1", "t", "y", "yes"]
        else:
            return False
    @staticmethod
    def read_peers(path:str)->Result[Dict[str,SummonContainerPayload],Exception]:
        # MICTLANX_ROUTER_PEERS_JSON_PATH = "/home/nacho/Programming/Python/mictlanx-router/peers.json"
        try:
            peers_configs:Dict[str, SummonContainerPayload] = {}
            if os.path.exists(str(path)):
                log.debug(f"Reading peers config from path: {path}")
                with open(path,"rb") as f:
                    log.debug(f"Before loading JSON: {path}")
                    data = J.loads(f.read())
                    log.debug({
                        "msg": "Loaded peers config",
                        "path": path,
                        "peers_count": len(data)
                    })

                    for k,v in data.items():
                        log.debug({
                            "peer_id": k,
                            **v
                        })
                        peers_configs[k] = SummonContainerPayload(
                            container_id  = v.get("container_id",k),
                            cpu_count     = int(v.get("cpu_count","2")),
                            envs          = v.get("envs"),
                            exposed_ports = list(map(lambda p: ExposedPort(**p, ip_addr=NONE, protocolo=NONE),v.get("exposed_ports",[]))),
                            force         = Some(v.get("force")),
                            hostname      = v.get("hostname",k),
                            image         = v.get("image"),
                            ip_addr       = Some(v.get("ip_addr","0.0.0.0")),
                            labels        = v.get("labels"),
                            memory        = int(v.get("memory", HF.parse_size("4GB"))),
                            mounts        = list(map(lambda m: MountX(**m),v.get("mounts",[]))),
                            network_id    = v.get("network_id","mictlanx"),
                            selected_node = Some(v.get("selected_node")),
                            shm_size      = NONE
                        )
                        # x = peers_configs[k]
                        # print(x.__dict__)
                        # print(x.exposed_ports[0])
                        # T.sleep(100)
            else:
                log.warning(f"Peers config file not found at path: {path}. Returning empty config.")
            return Ok(peers_configs)
        except Exception as e:
            log.error({
                "msg": "Error reading peers config",
                "path": path,
                "error": str(e)
            })
            return Err(e)
    @staticmethod
    def save_peers(path:str, peers_config:Dict[str, SummonContainerPayload]={})->Result[bool, Exception]:
        try:
            with open(path,"w") as f :
                raw = {}
                for k,v in peers_config.items():
                    raw[k] = v.to_dict()
                J.dump(raw,f, indent=4)
            return Ok(True)
        except Exception as e:
            return Err(e)

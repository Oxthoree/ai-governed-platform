package main

import (
	"fmt"
	"log"
)

type ModuleFunc func(params map[string]interface{}) (map[string]interface{}, error)

var ModuleRegistry = map[string]ModuleFunc{
	"restart_service": restartServiceModule,
}

func restartServiceModule(params map[string]interface{}) (map[string]interface{}, error) {
	serviceName, ok := params["service_name"].(string)
	if !ok || serviceName == "" {
		return nil, fmt.Errorf("missing or invalid 'service_name' parameter")
	}

	log.Printf("Executing [restart_service] on target: %s", serviceName)
	
	result := map[string]interface{}{
		"status":  "success",
		"message": fmt.Sprintf("Service %s restarted successfully (simulated)", serviceName),
	}
	
	return result, nil
}

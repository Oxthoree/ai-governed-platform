package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/url"
	"os"
	"os/signal"
	"time"

	"github.com/gorilla/websocket"
)

type ExecutionRequest struct {
	ExecutionID string                 `json:"execution_id"`
	Action      string                 `json:"action"`
	Parameters  map[string]interface{} `json:"parameters"`
}

type ExecutionResponse struct {
	AgentID     string                 `json:"agent_id"`
	ExecutionID string                 `json:"execution_id"`
	Status      string                 `json:"status"`
	Result      map[string]interface{} `json:"result,omitempty"`
	Error       string                 `json:"error,omitempty"`
}

var agentID = "agent-" + fmt.Sprintf("%d", time.Now().UnixNano())

func main() {
	log.SetFlags(log.LstdFlags | log.Lmicroseconds)
	log.Printf("Starting Agent ID: %s", agentID)

	controlPlaneHost := os.Getenv("CONTROL_PLANE_URL")
	if controlPlaneHost == "" {
		controlPlaneHost = "127.0.0.1:8000"
	}

	u := url.URL{Scheme: "ws", Host: controlPlaneHost, Path: fmt.Sprintf("/ws/%s", agentID)}
	log.Printf("Connecting to %s", u.String())

	var c *websocket.Conn
	var err error
	for {
		c, _, err = websocket.DefaultDialer.Dial(u.String(), nil)
		if err == nil {
			break
		}
		log.Printf("Dial error: %v. Retrying in 5 seconds...", err)
		time.Sleep(5 * time.Second)
	}
	defer c.Close()

	log.Println("Connected to Control Plane")

	done := make(chan struct{})

	go func() {
		defer close(done)
		for {
			_, message, err := c.ReadMessage()
			if err != nil {
				log.Println("Read err:", err)
				return
			}
			
			var req ExecutionRequest
			if err := json.Unmarshal(message, &req); err != nil {
				log.Printf("Invalid message format: %v", err)
				continue
			}

			handleExecution(c, req)
		}
	}()

	interrupt := make(chan os.Signal, 1)
	signal.Notify(interrupt, os.Interrupt)

	select {
	case <-done:
	case <-interrupt:
		log.Println("Interrupt received, closing connection...")
		err := c.WriteMessage(websocket.CloseMessage, websocket.FormatCloseMessage(websocket.CloseNormalClosure, ""))
		if err != nil {
			log.Println("write close err:", err)
		}
		select {
		case <-done:
		case <-time.After(time.Second):
		}
	}
}

func handleExecution(c *websocket.Conn, req ExecutionRequest) {
	log.Printf("Received execution request [%s]: action=%s", req.ExecutionID, req.Action)

	modFunc, exists := ModuleRegistry[req.Action]
	
	resp := ExecutionResponse{
		AgentID:     agentID,
		ExecutionID: req.ExecutionID,
	}

	if !exists {
		errMsg := fmt.Sprintf("Unknown action: %s", req.Action)
		log.Println(errMsg)
		resp.Status = "error"
		resp.Error = errMsg
	} else {
		result, err := modFunc(req.Parameters)
		if err != nil {
			log.Printf("Execution failed [%s]: %v", req.ExecutionID, err)
			resp.Status = "error"
			resp.Error = err.Error()
		} else {
			log.Printf("Execution successful [%s]", req.ExecutionID)
			resp.Status = "success"
			resp.Result = result
		}
	}

	respMsg, _ := json.Marshal(resp)
	if err := c.WriteMessage(websocket.TextMessage, respMsg); err != nil {
		log.Printf("Failed to send response: %v", err)
	}
}

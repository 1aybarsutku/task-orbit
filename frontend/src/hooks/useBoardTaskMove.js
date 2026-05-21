import { useMutation, useQueryClient } from "@tanstack/react-query"
import { updateTaskStatus } from "../api/workspaceApi"

export function useBoardTaskMove() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ taskId, status }) => updateTaskStatus(taskId, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["board-tasks"] })
      queryClient.invalidateQueries({ queryKey: ["tasks"] })
      queryClient.invalidateQueries({ queryKey: ["sprints"] })
    },
  })
}
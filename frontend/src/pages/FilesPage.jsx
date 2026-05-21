import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { getFiles, getUsers, uploadFiles } from '../api/workspaceApi'

export function FilesPage() {
  const queryClient = useQueryClient()

  const [note, setNote] = useState('')
  const [toUser, setToUser] = useState('')
  const [files, setFiles] = useState([])

  const filesQuery = useQuery({
    queryKey: ['files'],
    queryFn: getFiles,
  })

  const usersQuery = useQuery({
    queryKey: ['users'],
    queryFn: getUsers,
  })

  const uploadMutation = useMutation({
    mutationFn: uploadFiles,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['files'] })
      setNote('')
      setToUser('')
      setFiles([])
    },
  })

  const users = usersQuery.data || []

  const removeFile = (fileName) => {
    setFiles((prev) => prev.filter((file) => file.name !== fileName))
  }

  const handleUpload = () => {
    if (files.length === 0) return

    uploadMutation.mutate({
      note,
      to_user_id: toUser || null,
      files,
    })
  }

  return (
    <section className="page files-page">
      <div className="page-copy">
        <p className="eyebrow">Files</p>
        <h2>Dosya yükle ve gönder</h2>
        <p>Dosya seç, kime gönderileceğini belirle, istersen not ekle.</p>
      </div>

      <div className="panel simple-upload-panel">
        <select
          value={toUser}
          onChange={(event) => setToUser(event.target.value)}
        >
          <option value="">Kime gönderilecek?</option>
          {users.map((user) => (
            <option key={user.id} value={user.id}>
              {user.full_name || user.email || `User ${user.id}`}
            </option>
          ))}
        </select>

        <textarea
          placeholder="Not / açıklama"
          value={note}
          onChange={(event) => setNote(event.target.value)}
        />

        <label className="file-drop-zone">
          <span>Dosya seç</span>
          <input
            type="file"
            multiple
            onChange={(event) => setFiles(Array.from(event.target.files || []))}
          />
        </label>

        {files.length > 0 && (
          <div className="file-preview-list">
            {files.map((file) => (
              <div key={file.name} className="list-row">
                <div>
                  <strong>{file.name}</strong>
                  <div>{Math.round(file.size / 1000)} KB</div>
                </div>

                <button
                  type="button"
                  className="danger-button"
                  onClick={() => removeFile(file.name)}
                >
                  İptal
                </button>
              </div>
            ))}
          </div>
        )}

        <button
          type="button"
          className="ghost-button"
          disabled={files.length === 0 || uploadMutation.isPending}
          onClick={handleUpload}
        >
          {uploadMutation.isPending ? 'Yükleniyor...' : 'Dosyaları gönder'}
        </button>

        {uploadMutation.isSuccess && (
          <p className="success-message">Dosya gönderildi.</p>
        )}

        {uploadMutation.isError && (
          <p className="error-message">
            Dosya gönderilemedi: {uploadMutation.error.message}
          </p>
        )}
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Yüklenen dosyalar</strong>
          <span>{filesQuery.data?.length || 0}</span>
        </div>

        <div className="list-stack">
          {(filesQuery.data || []).map((item) => (
            <div key={item.id} className="list-row">
              <strong>{item.file_name}</strong>
              <span>{Math.round(item.file_size / 1000)} KB</span>
              <span>{item.note || 'Not yok'}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default FilesPage
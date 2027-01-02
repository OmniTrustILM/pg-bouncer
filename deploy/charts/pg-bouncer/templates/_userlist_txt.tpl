{{/*
PgBouncer reads two quotation marks inside a quoted value as one, and no other escape sequence.
*/}}
{{- define "pg-bouncer.userlist.quote" -}}
"{{ . | default "" | toString | replace "\"" "\"\"" }}"
{{- end }}
{{- define "pg-bouncer.userlist.txt" -}}
{{- $user := pluck "username" .Values.global.database .Values.database | compact | first }}
{{- $password := pluck "password" .Values.global.database .Values.database | compact | first }}
{{ include "pg-bouncer.userlist.quote" $user }} {{ include "pg-bouncer.userlist.quote" $password }}
{{- end }}

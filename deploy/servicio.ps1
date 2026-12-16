<#
    Funciones comunes de instalar_servidor.ps1 y actualizar_servidor.ps1 para que en el mismo
    servidor convivan varias instancias de la API (una carpeta, un servicio y un puerto cada una).
    No hace nada por si solo. Sin acentos: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
#>

function Misma-Carpeta([string]$a, [string]$b) {
    return ($a -and $b -and ($a.TrimEnd('\') -ieq $b.TrimEnd('\')))
}

function Es-De-Carpeta([string]$texto, [string]$carpeta) {
    # La barra final evita confundir C:\apps\thsa-api-server con C:\apps\thsa-api-server-prod.
    return $texto.IndexOf($carpeta.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase) -ge 0
}

function Listar-Instancias([string]$Raiz = "HKLM:\SYSTEM\CurrentControlSet\Services") {
    # Servicios instalados con NSSM, con la carpeta, la direccion y el puerto de uvicorn.
    foreach ($clave in Get-ChildItem $Raiz -ErrorAction SilentlyContinue) {
        $p = Get-ItemProperty "$($clave.PSPath)\Parameters" -ErrorAction SilentlyContinue
        if (-not $p -or -not $p.AppDirectory) { continue }
        $argumentos = "$($p.AppParameters)"
        [pscustomobject]@{
            Servicio = $clave.PSChildName
            Carpeta = "$($p.AppDirectory)"
            EscucharEn = if ($argumentos -match '--host\s+(\S+)') { $Matches[1] } else { "" }
            Puerto = if ($argumentos -match '--port\s+(\d+)') { [int]$Matches[1] } else { 0 }
        }
    }
}

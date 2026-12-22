import {build} from 'esbuild'
import {copyFileSync} from 'node:fs'
await build({entryPoints:['scene.mjs'],bundle:true,minify:true,outfile:'../web/scene.js'})
copyFileSync('node_modules/hyperframes/dist/hyperframe.runtime.iife.js','../web/runtime.js')

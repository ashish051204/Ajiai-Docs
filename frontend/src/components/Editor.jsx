import { useEditor, EditorContent } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import Underline from '@tiptap/extension-underline'
import { Bold, Italic, Underline as UnderlineIcon, Heading1, Heading2, List, ListOrdered, Undo2, Redo2, Quote } from 'lucide-react'
import { useEffect } from 'react'
const tools=[
  {label:'Bold',icon:Bold,run:e=>e.chain().focus().toggleBold().run(),active:e=>e.isActive('bold')},
  {label:'Italic',icon:Italic,run:e=>e.chain().focus().toggleItalic().run(),active:e=>e.isActive('italic')},
  {label:'Underline',icon:UnderlineIcon,run:e=>e.chain().focus().toggleUnderline().run(),active:e=>e.isActive('underline')},
  {label:'Heading 1',icon:Heading1,run:e=>e.chain().focus().toggleHeading({level:1}).run(),active:e=>e.isActive('heading',{level:1})},
  {label:'Heading 2',icon:Heading2,run:e=>e.chain().focus().toggleHeading({level:2}).run(),active:e=>e.isActive('heading',{level:2})},
  {label:'Bullet list',icon:List,run:e=>e.chain().focus().toggleBulletList().run(),active:e=>e.isActive('bulletList')},
  {label:'Numbered list',icon:ListOrdered,run:e=>e.chain().focus().toggleOrderedList().run(),active:e=>e.isActive('orderedList')},
  {label:'Quote',icon:Quote,run:e=>e.chain().focus().toggleBlockquote().run(),active:e=>e.isActive('blockquote')},
]
export default function Editor({content,onChange,editable=true}){
 const editor=useEditor({extensions:[StarterKit,Underline],content,editable,editorProps:{attributes:{class:'tiptap',spellcheck:'false'}} ,onUpdate:({editor})=>onChange?.(editor.getHTML())})
 useEffect(()=>{if(editor&&content!==editor.getHTML())editor.commands.setContent(content||'<p></p>',false)},[content,editor])
 useEffect(()=>{editor?.setEditable(editable)},[editor,editable])
 if(!editor)return null
 return <div className={`editor-frame ${!editable?'read-only':''}`}><div className="toolbar">{tools.map(({label,icon:Icon,run,active})=><button key={label} title={label} type="button" className={`tool-btn ${active(editor)?'selected':''}`} onClick={()=>run(editor)} disabled={!editable}><Icon size={16}/></button>)}<span className="toolbar-divider"/><button title="Undo" className="tool-btn" type="button" onClick={()=>editor.chain().focus().undo().run()} disabled={!editable}><Undo2 size={16}/></button><button title="Redo" className="tool-btn" type="button" onClick={()=>editor.chain().focus().redo().run()} disabled={!editable}><Redo2 size={16}/></button></div><EditorContent editor={editor}/></div>
}

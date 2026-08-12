import { useState, useRef } from 'react';
import { useChatMutation } from '../hooks/useGateway';

export default function PlaygroundPage() {
  const [prompt, setPrompt] = useState('');
  const [selectedModel, setSelectedModel] = useState('gemini/gemini-2.5-flash');
  const [response, setResponse] = useState<string | null>(null);
  const chatMutation = useChatMutation();
  const inputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!prompt.trim() || chatMutation.isPending) return;

    chatMutation.mutate(
      {
        model: selectedModel,
        messages: [{ role: 'user', content: prompt }],
        endpoint: '/playground',
      },
      {
        onSuccess: (data) => setResponse(data.content),
      }
    );
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="flex-1 w-full flex flex-col antialiased h-full relative overflow-hidden">
      {/* Background decoration */}
      <div 
        className="absolute inset-0 pointer-events-none"
        style={{
          background: 'radial-gradient(circle at 50% 40%, rgba(142, 172, 205, 0.15) 0%, rgba(210, 146, 255, 0.1) 20%, rgba(18, 19, 21, 1) 60%)'
        }}
      />
      <div className="absolute bottom-0 left-0 w-64 h-64 bg-primary/5 blur-[100px] rounded-full pointer-events-none -translate-x-1/2 translate-y-1/2" />
      <div className="absolute bottom-0 right-0 w-64 h-64 bg-secondary/5 blur-[100px] rounded-full pointer-events-none translate-x-1/2 translate-y-1/2" />

      {/* Main Content Area */}
      <main className="flex-1 w-full flex flex-col items-center justify-center relative z-10 px-6 overflow-y-auto">
        {/* Header Text - Pushes up when there is a response */}
        <h1 className={`font-headline-lg text-4xl font-medium text-on-surface text-center select-none tracking-tight transition-all duration-500 ${response ? 'mb-8 mt-12' : 'mb-12'}`}>
          What's next?
        </h1>
        
        {/* Input Pill */}
        <div className="w-full max-w-[800px] relative z-10 group">
          <form 
            onSubmit={handleSubmit}
            className="w-full flex items-center bg-surface-container/80 backdrop-blur-xl border border-white/5 rounded-full h-16 px-4 transition-all duration-300 ease-out hover:border-white/10 hover:bg-surface-container focus-within:ring-1 focus-within:ring-primary/50 focus-within:border-primary/50 focus-within:shadow-[0_0_20px_rgba(171,201,236,0.1)]"
          >
            {/* Plus Button */}
            <button type="button" aria-label="Add attachment" className="w-10 h-10 flex items-center justify-center rounded-full text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high transition-colors focus:outline-none">
              <span className="material-symbols-outlined font-light">add</span>
            </button>
            
            {/* Input Field */}
            <input 
              ref={inputRef}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              onKeyDown={handleKeyDown}
              className="flex-1 bg-transparent border-none text-on-surface font-body-lg text-body-lg placeholder:text-on-surface-variant focus:ring-0 focus:outline-none px-4" 
              placeholder="Ask PromptScope" 
              type="text" 
              disabled={chatMutation.isPending}
            />
            
            {/* Right Actions */}
            <div className="flex items-center gap-2">
              {/* Model Dropdown */}
              <div className="relative hidden sm:flex items-center">
                <select 
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  className="appearance-none outline-none items-center gap-1 pl-3 pr-8 py-1.5 rounded-full border border-white/10 text-xs font-medium text-on-surface-variant hover:bg-white/5 transition-colors bg-transparent cursor-pointer"
                >
                  <option value="gemini/gemini-2.5-flash" className="bg-surface text-on-surface">Gemini 2.5 Flash</option>
                  <option value="groq/llama-3.1-8b-instant" className="bg-surface text-on-surface">Groq Llama 3.1 8B</option>
                </select>
                <span className="material-symbols-outlined text-[16px] absolute right-2 pointer-events-none text-on-surface-variant">expand_more</span>
              </div>
              
              {/* Mic Button - Hide when typing */}
              {!prompt.trim() && (
                <button type="button" aria-label="Use microphone" className="w-10 h-10 flex items-center justify-center rounded-full text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high transition-colors focus:outline-none">
                  <span className="material-symbols-outlined font-light">mic</span>
                </button>
              )}
              
              {/* Send/Submit */}
              {prompt.trim() && (
                <button 
                  type="submit" 
                  aria-label="Send message" 
                  disabled={chatMutation.isPending}
                  className="w-10 h-10 flex items-center justify-center rounded-full bg-primary text-on-primary hover:bg-primary-container hover:text-on-primary-container transition-colors focus:outline-none disabled:opacity-50"
                >
                  {chatMutation.isPending ? (
                    <span className="material-symbols-outlined text-[20px] animate-spin">progress_activity</span>
                  ) : (
                    <span className="material-symbols-outlined text-[20px] ml-0.5">send</span>
                  )}
                </button>
              )}
            </div>
          </form>
        </div>

        {/* Response Area */}
        {response && (
          <div className="w-full max-w-[800px] mt-8 mb-12 animate-fade-in">
            <div className="glass-panel p-8 rounded-[32px] border border-white/5 bg-surface-container/30 backdrop-blur-md">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center text-primary">
                  <span className="material-symbols-outlined text-[18px]">temp_preferences_custom</span>
                </div>
                <h3 className="text-sm font-medium text-primary uppercase tracking-wider">Response</h3>
              </div>
              <div className="text-on-surface leading-relaxed whitespace-pre-wrap font-body-lg">
                {response}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

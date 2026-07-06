import { useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Header } from './components/Header';
import { Footer } from './components/Footer';
import { HomeView } from './features/home/HomeView';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 1000 * 60 * 5, // 5 minutes
    },
  },
});

function App() {
  const [searchQuery, setSearchQuery] = useState('');

  return (
    <QueryClientProvider client={queryClient}>
      <div className="min-h-screen font-body-md text-on-surface flex flex-col relative overflow-x-hidden">
        {/* Background Blobs */}
        <div className="bg-blob blob-1"></div>
        <div className="bg-blob blob-2"></div>

        <Header setSearchQuery={setSearchQuery} />
        
        <main className="flex-grow pt-32 pb-32 w-full max-w-[800px] mx-auto px-4 md:px-10">
          <HomeView searchQuery={searchQuery} />
        </main>

        <Footer />
      </div>
    </QueryClientProvider>
  );
}

export default App;

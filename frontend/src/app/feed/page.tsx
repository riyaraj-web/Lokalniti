"use client";

import { useState, useEffect } from "react";
import { communityAPI } from "@/lib/api";
import CommunityPost from "@/components/CommunityPost";

export default function FeedPage() {
  const [pincode, setPincode] = useState("201001");
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [newPostContent, setNewPostContent] = useState("");
  const [showNewPost, setShowNewPost] = useState(false);

  const fetchPosts = async () => {
    setLoading(true);
    try {
      const response = await communityAPI.getPosts(pincode);
      setPosts(response.data);
    } catch (error) {
      console.error("Error fetching posts:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePost = async () => {
    if (!newPostContent.trim()) return;

    try {
      await communityAPI.createPost(newPostContent, pincode);
      setNewPostContent("");
      setShowNewPost(false);
      fetchPosts();
    } catch (error) {
      console.error("Error creating post:", error);
    }
  };

  const handleUpvote = async (postId: string) => {
    try {
      await communityAPI.upvotePost(postId);
      fetchPosts();
    } catch (error) {
      console.error("Error upvoting post:", error);
    }
  };

  useEffect(() => {
    fetchPosts();
  }, [pincode]);

  return (
    <main className="min-h-screen bg-gradient-to-br from-purple-50 to-white">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-purple-700 mb-2">
            Community Feed
          </h1>
          <p className="text-gray-600">
            Local updates from your neighborhood
          </p>
        </header>

        <div className="max-w-3xl mx-auto">
          {/* Pincode Input */}
          <div className="bg-white rounded-lg shadow-md p-4 mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Pincode
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={pincode}
                onChange={(e) => setPincode(e.target.value)}
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500"
                placeholder="Enter pincode"
              />
              <button
                onClick={fetchPosts}
                className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700"
              >
                Refresh
              </button>
            </div>
          </div>

          {/* New Post Button */}
          <div className="mb-6">
            <button
              onClick={() => setShowNewPost(!showNewPost)}
              className="w-full bg-purple-600 text-white px-6 py-3 rounded-lg hover:bg-purple-700 font-medium"
            >
              {showNewPost ? "Cancel" : "+ Create New Post"}
            </button>
          </div>

          {/* New Post Form */}
          {showNewPost && (
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h3 className="text-lg font-semibold mb-3">Create a Post</h3>
              <textarea
                value={newPostContent}
                onChange={(e) => setNewPostContent(e.target.value)}
                placeholder="Share something with your community..."
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 mb-3"
                rows={4}
              />
              <button
                onClick={handleCreatePost}
                disabled={!newPostContent.trim()}
                className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                Post
              </button>
            </div>
          )}

          {/* Posts List */}
          <div className="space-y-4">
            {loading ? (
              <div className="bg-white rounded-lg shadow-md p-6 text-center">
                <p className="text-gray-500">Loading posts...</p>
              </div>
            ) : posts.length > 0 ? (
              posts.map((post: any) => (
                <CommunityPost
                  key={post.id}
                  post={post}
                  onUpvote={handleUpvote}
                />
              ))
            ) : (
              <div className="bg-white rounded-lg shadow-md p-6 text-center">
                <p className="text-gray-500">
                  No posts yet. Be the first to share!
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}

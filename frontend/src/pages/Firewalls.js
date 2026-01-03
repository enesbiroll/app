import React, { useState, useEffect } from 'react';
import { getFirewalls, createFirewall } from '../services/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { toast } from 'sonner';

const Firewalls = () => {
  const [firewalls, setFirewalls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [formData, setFormData] = useState({
    nas_identifier: '',
    nas_ip_address: '',
    nas_type: 'mikrotik',
    location: '',
    description: ''
  });

  useEffect(() => {
    fetchFirewalls();
  }, []);

  const fetchFirewalls = async () => {
    try {
      const data = await getFirewalls();
      setFirewalls(data);
    } catch (error) {
      toast.error('Failed to load firewalls');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await createFirewall(formData);
      toast.success('Firewall registered successfully');
      setDialogOpen(false);
      resetForm();
      fetchFirewalls();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Operation failed');
    }
  };

  const resetForm = () => {
    setFormData({
      nas_identifier: '',
      nas_ip_address: '',
      nas_type: 'mikrotik',
      location: '',
      description: ''
    });
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    toast.success('Copied to clipboard');
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64"><div className="text-slate-400">Loading...</div></div>;
  }

  return (
    <div className="space-y-6" data-testid="firewalls-page">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2">Firewalls / NAS</h2>
          <p className="text-slate-400">Manage network access servers</p>
        </div>
        
        <Dialog open={dialogOpen} onOpenChange={(open) => { setDialogOpen(open); if (!open) resetForm(); }}>
          <DialogTrigger asChild>
            <Button className="bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600">
              <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
              </svg>
              Register Firewall
            </Button>
          </DialogTrigger>
          
          <DialogContent className="bg-slate-800 border-slate-700 text-white max-w-2xl">
            <DialogHeader>
              <DialogTitle className="text-white">Register New Firewall</DialogTitle>
            </DialogHeader>
            
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="nas_identifier" className="text-slate-200">NAS Identifier *</Label>
                  <Input
                    id="nas_identifier"
                    value={formData.nas_identifier}
                    onChange={(e) => setFormData({...formData, nas_identifier: e.target.value})}
                    required
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="nas_ip_address" className="text-slate-200">NAS IP Address *</Label>
                  <Input
                    id="nas_ip_address"
                    value={formData.nas_ip_address}
                    onChange={(e) => setFormData({...formData, nas_ip_address: e.target.value})}
                    required
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="nas_type" className="text-slate-200">NAS Type *</Label>
                <Select value={formData.nas_type} onValueChange={(value) => setFormData({...formData, nas_type: value})}>
                  <SelectTrigger className="bg-slate-700/50 border-slate-600 text-white">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent className="bg-slate-800 border-slate-700">
                    <SelectItem value="mikrotik">MikroTik</SelectItem>
                    <SelectItem value="pfsense">pfSense</SelectItem>
                    <SelectItem value="fortigate">FortiGate</SelectItem>
                    <SelectItem value="cisco">Cisco</SelectItem>
                    <SelectItem value="aruba">Aruba</SelectItem>
                    <SelectItem value="other">Other</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="location" className="text-slate-200">Location</Label>
                <Input
                  id="location"
                  value={formData.location}
                  onChange={(e) => setFormData({...formData, location: e.target.value})}
                  className="bg-slate-700/50 border-slate-600 text-white"
                />
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="description" className="text-slate-200">Description</Label>
                <Input
                  id="description"
                  value={formData.description}
                  onChange={(e) => setFormData({...formData, description: e.target.value})}
                  className="bg-slate-700/50 border-slate-600 text-white"
                />
              </div>
              
              <div className="flex justify-end space-x-3 pt-4">
                <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }} className="border-slate-600 text-slate-300 hover:bg-slate-700">
                  Cancel
                </Button>
                <Button type="submit" className="bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600">
                  Register Firewall
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      <Card className="bg-slate-800/50 border-slate-700 backdrop-blur">
        <CardHeader>
          <CardTitle className="text-white">Registered Firewalls ({firewalls.length})</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {firewalls.map((firewall) => (
              <div key={firewall.id} className="p-4 bg-slate-700/30 rounded-lg border border-slate-600">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <h3 className="text-lg font-semibold text-white">{firewall.nas_identifier}</h3>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium border ${
                        firewall.status === 'active'
                          ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30'
                          : 'bg-slate-500/20 text-slate-400 border-slate-500/30'
                      }`}>
                        {firewall.status}
                      </span>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4 mt-4">
                      <div>
                        <p className="text-xs text-slate-400 mb-1">IP Address</p>
                        <p className="text-sm text-slate-200 font-mono">{firewall.nas_ip_address}</p>
                      </div>
                      <div>
                        <p className="text-xs text-slate-400 mb-1">Type</p>
                        <p className="text-sm text-slate-200">{firewall.nas_type}</p>
                      </div>
                      <div>
                        <p className="text-xs text-slate-400 mb-1">Location</p>
                        <p className="text-sm text-slate-200">{firewall.location || '-'}</p>
                      </div>
                      <div>
                        <p className="text-xs text-slate-400 mb-1">Description</p>
                        <p className="text-sm text-slate-200">{firewall.description || '-'}</p>
                      </div>
                    </div>
                    
                    <div className="mt-4 space-y-2">
                      <div className="flex items-center space-x-2">
                        <p className="text-xs text-slate-400">RADIUS Secret:</p>
                        <code className="text-xs text-amber-400 bg-slate-900/50 px-2 py-1 rounded font-mono">{firewall.nas_secret}</code>
                        <Button
                          size="sm"
                          variant="ghost"
                          onClick={() => copyToClipboard(firewall.nas_secret)}
                          className="h-6 text-slate-400 hover:text-white"
                        >
                          Copy
                        </Button>
                      </div>
                      <div className="flex items-center space-x-2">
                        <p className="text-xs text-slate-400">API Key:</p>
                        <code className="text-xs text-cyan-400 bg-slate-900/50 px-2 py-1 rounded font-mono">{firewall.api_key}</code>
                        <Button
                          size="sm"
                          variant="ghost"
                          onClick={() => copyToClipboard(firewall.api_key)}
                          className="h-6 text-slate-400 hover:text-white"
                        >
                          Copy
                        </Button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
            
            {firewalls.length === 0 && (
              <div className="py-12 text-center text-slate-400">No firewalls registered</div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Firewalls;